"""Vectorized geometric predicates for pick training."""

import itertools
import torch

from twin_tools import task

from training.interface import (
    quat_rotate,
    grasp_pose,
)


def cube_corners(cube):

    signs = torch.tensor(
        list(itertools.product(
            [-1.0, 1.0], repeat=3
        )),
        dtype=cube.dtype,
        device=cube.device
    )

    local = (
        signs * task.CUBE_EDGE / 2
    )

    n = cube.shape[0]

    return (
        quat_rotate(
            cube[:, None, 3:7].expand(
                n, 8, 4
            ),
            local[None].expand(
                n, 8, 3
            )
        )
        + cube[:, None, :3]
    )


def pick_predicates(scene):

    cube = scene.body_poses()[
        :, scene.body_indices["cube"]
    ]

    corners = cube_corners(cube)

    bottom = corners[:, :, 2].amin(
        dim=1
    )

    grasp_pos, grasp_quat = grasp_pose(
        scene
    )

    inverse = grasp_quat.clone()
    inverse[:, :3] *= -1

    local = quat_rotate(
        inverse[:, None, :].expand(
            -1, 8, -1
        ),
        corners - grasp_pos[:, None, :]
    )

    low = local.amin(dim=1)
    high = local.amax(dim=1)

    q = scene.robot_positions()

    left_gap = low[:, 0] + q[:, 6]
    right_gap = q[:, 7] - high[:, 0]

    left_contact = (
        (left_gap >= -0.002)
        & (left_gap <= 0.002)
    )

    right_contact = (
        (right_gap >= -0.002)
        & (right_gap <= 0.002)
    )

    # Simplified finger dimensions:
    # width 20 mm, height 25.35 mm.
    overlap_y = (
        torch.minimum(
            high[:, 1],
            torch.full_like(
                bottom, 0.010
            )
        )
        - torch.maximum(
            low[:, 1],
            torch.full_like(
                bottom, -0.010
            )
        )
    )

    overlap_z = (
        torch.minimum(
            high[:, 2],
            torch.full_like(
                bottom, 0.012675
            )
        )
        - torch.maximum(
            low[:, 2],
            torch.full_like(
                bottom, -0.012675
            )
        )
    )

    overlap = (
        (overlap_y > 0)
        & (overlap_z > 0)
    )

    holding = (
        left_contact
        & right_contact
        & overlap
        & (bottom >= task.TABLE_Z + 0.010)
    )

    lifted = (
        bottom > task.TABLE_Z + 0.040
    )

    distance = torch.linalg.vector_norm(
        cube[:, :3] - grasp_pos,
        dim=1
    )

    return {
        "holding": holding,
        "lifted": lifted,
        "bottom": bottom,
        "distance": distance,
        "left_gap": left_gap,
        "right_gap": right_gap,
    }


def place_predicates(scene):
    """Vectorized placement success conditions."""

    poses = scene.body_poses()

    cube = poses[:, scene.body_indices["cube"]]
    box = poses[:, scene.body_indices["box"]]

    corners = cube_corners(cube)

    # Cube corners relative to the box.
    inverse = box[:, 3:7].clone()
    inverse[:, :3] *= -1

    local = quat_rotate(
        inverse[:, None, :].expand(-1, 8, -1),
        corners - box[:, None, :3]
    )

    half = task.BOX_INNER / 2 + 0.001

    footprint = (
        local[:, :, :2].abs().amax(dim=(1, 2))
        <= half
    )

    bottom = local[:, :, 2].amin(dim=1)

    below_rim = bottom < task.BOX_WALL_HEIGHT
    above_floor = bottom >= -0.001

    # Cube linear velocity.
    import warp as wp

    velocities = wp.to_torch(
        scene.state.body_qd
    ).reshape(scene.num_envs, -1, 6)

    speed = torch.linalg.vector_norm(
        velocities[:, scene.body_indices["cube"], 3:6],
        dim=1
    )

    resting = speed < 0.05

    inside = (
        footprint
        & below_rim
        & above_floor
        & resting
    )

    # Cube bounds relative to the grasp frame.
    grasp_pos, grasp_quat = grasp_pose(scene)

    inverse = grasp_quat.clone()
    inverse[:, :3] *= -1

    local = quat_rotate(
        inverse[:, None, :].expand(-1, 8, -1),
        corners - grasp_pos[:, None, :]
    )

    low = local.amin(dim=1)
    high = local.amax(dim=1)

    q = scene.robot_positions()

    # Simplified finger bounding boxes.
    left_min = -q[:, 6] - 0.008
    left_max = -q[:, 6]

    right_min = q[:, 7]
    right_max = q[:, 7] + 0.008

    clear_yz = (
        (low[:, 1] > 0.012)
        | (high[:, 1] < -0.012)
        | (low[:, 2] > 0.014675)
        | (high[:, 2] < -0.014675)
    )

    left_clear = (
        (low[:, 0] > left_max + 0.002)
        | (high[:, 0] < left_min - 0.002)
        | clear_yz
    )

    right_clear = (
        (low[:, 0] > right_max + 0.002)
        | (high[:, 0] < right_min - 0.002)
        | clear_yz
    )

    empty = left_clear & right_clear

    release = (
        footprint & below_rim
        & above_floor & empty
    )

    placed = inside & empty

    target = box[:, :3].clone()
    target[:, 2] += 0.08

    distance = torch.linalg.vector_norm(
        cube[:, :3] - target,
        dim=1
    )

    return {
        "inside": inside,
        "empty": empty,
        "release": release,
        "placed": placed,
        "distance": distance,
        "speed": speed,
    }
