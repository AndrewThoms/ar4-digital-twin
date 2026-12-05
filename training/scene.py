"""Parallel Newton physics scene for AR4 pick-and-place."""

import numpy as np
import newton
import warp as wp
import torch

from twin.build import build, translation
from twin_tools import task


DT = 0.001
CONTROL_DT = 0.02
SUBSTEPS = 20
JAW_RAMP_S = 0.1
CONTACT_TIMECONST = 0.002

ROBOT_JOINTS = [
    "J1", "J2", "J3", "J4",
    "J5", "J6", "JAW1", "JAW2"
]


def contact_config(density=1000.0):
    return newton.ModelBuilder.ShapeConfig(
        density=density,
        mu=task.CUBE_FRICTION,
        ke=1.0 / CONTACT_TIMECONST**2,
        kd=2.0 / CONTACT_TIMECONST,
        gap=0.005
    )


def build_world():
    """Construct one complete task world."""

    builder = newton.ModelBuilder()

    build(builder)

    robot_shape_count = builder.shape_count

    # Disable robot self-collision, following the course guide.
    # Robot contacts with the cube, box and table remain enabled.
    for i in range(robot_shape_count):
        for j in range(i + 1, robot_shape_count):
            builder.add_shape_collision_filter_pair(i, j)

    # Initial object positions are placeholders.
    # Episode resets will use task.sample_placements().
    cube = builder.add_body(
        xform=translation(
            x=0.30,
            y=0.05,
            z=task.TABLE_Z + task.CUBE_EDGE / 2
        ),
        label="cube"
    )

    h = task.CUBE_EDGE / 2

    builder.add_shape_box(
        cube,
        hx=h,
        hy=h,
        hz=h,
        cfg=contact_config(
            task.CUBE_MASS / task.CUBE_EDGE**3
        ),
        label="cube_shape"
    )

    # Dynamic open-top box, constructed from five plates.
    inner = task.BOX_INNER
    t = task.BOX_WALL_THICKNESS
    height = task.BOX_WALL_HEIGHT
    outer = inner + 2 * t

    box_volume = (
        outer**2 * t
        + 2 * outer * t * height
        + 2 * inner * t * height
    )

    box_density = task.BOX_MASS / box_volume

    box = builder.add_body(
        xform=translation(
            x=0.30,
            y=-0.20,
            z=task.TABLE_Z
        ),
        label="box"
    )

    cfg = contact_config(box_density)

    # Bottom plate.
    builder.add_shape_box(
        box,
        xform=translation(z=t / 2),
        hx=outer / 2,
        hy=outer / 2,
        hz=t / 2,
        cfg=cfg,
        label="box_floor"
    )

    wall_center = inner / 2 + t / 2
    wall_z = t + height / 2

    for side in (-1, 1):

        builder.add_shape_box(
            box,
            xform=translation(
                x=side * wall_center,
                z=wall_z
            ),
            hx=t / 2,
            hy=outer / 2,
            hz=height / 2,
            cfg=cfg,
            label=f"box_wall_x_{side}"
        )

        builder.add_shape_box(
            box,
            xform=translation(
                y=side * wall_center,
                z=wall_z
            ),
            hx=inner / 2,
            hy=t / 2,
            hz=height / 2,
            cfg=cfg,
            label=f"box_wall_y_{side}"
        )

    return builder


class Scene:
    """Physics and position control for replicated worlds."""

    def __init__(self, num_envs=4, device="cpu"):

        self.num_envs = num_envs
        self.device = device

        single = build_world()

        self.bodies_per_world = single.body_count
        self.joints_per_world = single.joint_count

        # Inspect local indices before replication.
        local = single.finalize(device=device)

        self.q_per_world = local.joint_coord_count
        self.dof_per_world = local.joint_dof_count

        self.targets_per_world = len(
            local.joint_target_q.numpy()
        )

        joints = [
            single.joint_label.index(label)
            for label in ROBOT_JOINTS
        ]

        self.q_indices = (
            local.joint_q_start.numpy()[joints]
        )

        self.dof_indices = (
            local.joint_qd_start.numpy()[joints]
        )

        self.target_indices = (
            local.joint_target_q_start.numpy()[joints]
        )

        self.body_indices = {
            label: i
            for i, label in enumerate(single.body_label)
        }

        builder = newton.ModelBuilder()

        builder.replicate(
            single,
            world_count=num_envs
        )

        builder.add_ground_plane(
            height=task.TABLE_Z,
            cfg=contact_config(),
            label="table"
        )

        self.model = builder.finalize(device=device)

        assert self.model.body_count == (
            num_envs * self.bodies_per_world
        )

        assert self.model.joint_coord_count == (
            num_envs * self.q_per_world
        )

        # Global robot indices for each replicated world.
        worlds = np.arange(num_envs)[:, None]

        self.q_ids = (
            worlds * self.q_per_world
            + self.q_indices
        )

        self.dof_ids = (
            worlds * self.dof_per_world
            + self.dof_indices
        )

        self.target_ids = (
            worlds * self.targets_per_world
            + self.target_indices
        )

        self.configure_drives()
        self.configure_contacts()

        self.state = self.model.state()
        self.next_state = self.model.state()
        self.control = self.model.control()

        self.solver = newton.solvers.SolverMuJoCo(
            self.model,
            separate_worlds=True,
            cone="elliptic",
            impratio=10.0,
            ls_iterations=100,
            nconmax=128,
            njmax=256
        )

        self.initialize_state()

    def configure_drives(self):

        model = self.model

        lower = model.joint_limit_lower.numpy()
        upper = model.joint_limit_upper.numpy()

        effort = model.joint_effort_limit.numpy()
        velocity = model.joint_velocity_limit.numpy()

        mode = model.joint_target_mode.numpy().copy()
        ke = model.joint_target_ke.numpy().copy()
        kd = model.joint_target_kd.numpy().copy()

        ids = self.dof_ids

        saturation = np.array(
            [0.05] * 6 + [0.001] * 2
        )

        mode[ids] = int(
            newton.JointTargetMode.POSITION
        )

        ke[ids] = effort[ids] / saturation
        kd[ids] = effort[ids] / velocity[ids]

        model.joint_target_mode.assign(mode)
        model.joint_target_ke.assign(ke)
        model.joint_target_kd.assign(kd)

        self.lower = torch.tensor(
            lower[ids[0]],
            device=self.device
        )

        self.upper = torch.tensor(
            upper[ids[0]],
            device=self.device
        )

        self.velocity = torch.tensor(
            velocity[ids[0]],
            device=self.device
        )

    def configure_contacts(self):

        model = self.model

        for array, value in (
            (
                model.shape_material_mu,
                task.CUBE_FRICTION
            ),
            (
                model.shape_material_ke,
                1.0 / CONTACT_TIMECONST**2
            ),
            (
                model.shape_material_kd,
                2.0 / CONTACT_TIMECONST
            ),
        ):
            values = array.numpy().copy()
            values[:] = value
            array.assign(values)

    def initialize_state(self):

        q = self.model.joint_q.numpy().copy()

        # Initial diagnostic pose: zero arm angles,
        # both jaws fully open.
        q[self.q_ids[:, :6]] = 0.0

        q[self.q_ids[:, 6:]] = (
            self.upper[6:].cpu().numpy()
        )

        self.model.joint_q.assign(q)

        self.state.joint_q.assign(q)

        newton.eval_fk(
            self.model,
            self.state.joint_q,
            self.state.joint_qd,
            self.state
        )

        self.target_ids_t = torch.tensor(
            self.target_ids,
            dtype=torch.long,
            device=self.device
        )

        self.target_buffer = wp.to_torch(
            self.control.joint_target_q
        )

        self.targets = torch.zeros(
            (self.num_envs, 8),
            device=self.device
        )

        self.targets[:, 6:] = self.upper[6:]

        self.jaw_target = (
            self.targets[:, 6:].clone()
        )

        self.target_buffer[
            self.target_ids_t
        ] = self.targets

    def step(self, targets):
        """Advance one 20 ms control interval."""

        targets = torch.as_tensor(
            targets,
            dtype=torch.float32,
            device=self.device
        )

        assert targets.shape == (
            self.num_envs, 8
        )

        targets = torch.maximum(
            torch.minimum(targets, self.upper),
            self.lower
        )

        self.targets.copy_(targets)

        ramp_step = (
            (self.upper[6:] - self.lower[6:])
            * DT / JAW_RAMP_S
        )

        for _ in range(SUBSTEPS):

            difference = (
                self.targets[:, 6:]
                - self.jaw_target
            )

            self.jaw_target.add_(
                torch.maximum(
                    torch.minimum(
                        difference, ramp_step
                    ),
                    -ramp_step
                )
            )

            self.target_buffer[
                self.target_ids_t[:, :6]
            ] = self.targets[:, :6]

            self.target_buffer[
                self.target_ids_t[:, 6:]
            ] = self.jaw_target

            self.state.clear_forces()

            self.solver.step(
                self.state,
                self.next_state,
                self.control,
                None,
                DT
            )

            self.state, self.next_state = (
                self.next_state, self.state
            )

    def body_poses(self):

        return wp.to_torch(
            self.state.body_q
        ).reshape(
            self.num_envs,
            self.bodies_per_world,
            7
        )

    def robot_positions(self):

        q = wp.to_torch(self.state.joint_q)

        ids = torch.as_tensor(
            self.q_ids,
            device=self.device
        )

        return q[ids]

    def reset_worlds(self, env_ids, arm, cube, box, jaw_opening=None):
        """Reset selected worlds without changing other worlds."""

        ids = torch.as_tensor(
            env_ids,
            dtype=torch.long,
            device=self.device
        )

        if ids.numel() == 0:
            return

        arm = torch.as_tensor(
            arm,
            dtype=torch.float32,
            device=self.device
        )

        cube = torch.as_tensor(
            cube,
            dtype=torch.float32,
            device=self.device
        )

        box = torch.as_tensor(
            box,
            dtype=torch.float32,
            device=self.device
        )

        q = wp.to_torch(
            self.state.joint_q
        ).reshape(
            self.num_envs,
            self.q_per_world
        )

        qd = wp.to_torch(
            self.state.joint_qd
        ).reshape(
            self.num_envs,
            self.dof_per_world
        )

        # Reset arm and open both jaws.
        q[ids, :6] = arm
        if jaw_opening is None:
            jaw_opening = self.upper[6:]

        jaw_opening = torch.as_tensor(
            jaw_opening,
            dtype=torch.float32,
            device=self.device
        )

        q[ids, 6:8] = jaw_opening

        # Reset cube and box free joints.
        q[ids, 8:15] = cube
        q[ids, 15:22] = box

        # Clear all velocities in selected worlds.
        qd[ids] = 0.0

        # Synchronize controller targets.
        self.targets[ids, :6] = arm
        self.targets[ids, 6:] = jaw_opening
        self.jaw_target[ids] = jaw_opening

        self.target_buffer[
            self.target_ids_t[ids]
        ] = self.targets[ids]

        # Update rigid body transforms.
        newton.eval_fk(
            self.model,
            self.state.joint_q,
            self.state.joint_qd,
            self.state
        )

        # Reset the solver's internal state.
        mask = torch.zeros(
            self.num_envs + 1,
            dtype=torch.bool,
            device=self.device
        )

        mask[ids] = True

        self.solver.reset(
            self.state,
            world_mask=wp.from_torch(
                mask,
                dtype=wp.bool
            ),
            flags=0
        )

        # Synchronize the alternate state buffer.
        for name in [
            "joint_q",
            "joint_qd",
            "body_q",
            "body_qd"
        ]:
            wp.copy(
                getattr(self.next_state, name),
                getattr(self.state, name)
            )

        self.state.clear_forces()
        self.next_state.clear_forces()

    def set_world_gravity(self, env_ids, enabled):
        """Enable or disable gravity in selected worlds."""

        ids = torch.as_tensor(
            env_ids,
            dtype=torch.long
        ).cpu().numpy()

        if len(ids) == 0:
            return

        gravity = self.model.gravity.numpy()

        gravity[ids] = (
            [0.0, 0.0, -9.81]
            if enabled
            else [0.0, 0.0, 0.0]
        )

        self.model.set_gravity(gravity)

        self.solver.notify_model_changed(
            newton.ModelFlags.MODEL_PROPERTIES
        )
