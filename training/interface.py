"""Shared observation and action interface for PPO skills."""

import torch
import warp as wp

from twin_tools.skill import (
    OBS_DIM,
    ACT_DIM,
    CONTROL_HZ,
)

from training.kinematics import GRASP_OFFSET


def quat_rotate(q, v):
    """Rotate vectors using XYZW quaternions."""

    xyz = q[..., :3]
    w = q[..., 3:4]

    t = 2.0 * torch.cross(
        xyz, v, dim=-1
    )

    return v + w * t + torch.cross(
        xyz, t, dim=-1
    )


def robot_velocities(scene):

    qd = wp.to_torch(
        scene.state.joint_qd
    ).reshape(
        scene.num_envs,
        scene.dof_per_world
    )

    return qd[:, :8]


def grasp_pose(scene):

    # Body 6 is the final arm link.
    wrist = scene.body_poses()[:, 6]

    quat = wrist[:, 3:7]

    offset = torch.zeros_like(
        wrist[:, :3]
    )

    offset[:, 2] = GRASP_OFFSET

    position = (
        wrist[:, :3]
        + quat_rotate(quat, offset)
    )

    return position, quat


def observations(scene, last_action):

    q = scene.robot_positions()
    qd = robot_velocities(scene)

    poses = scene.body_poses()

    cube = poses[
        :, scene.body_indices["cube"]
    ]

    box = poses[
        :, scene.body_indices["box"]
    ]

    grasp_pos, grasp_quat = grasp_pose(
        scene
    )

    jaw_opening = q[:, 6:8].sum(
        dim=1, keepdim=True
    )

    obs = torch.cat([
        q[:, :6],
        qd[:, :6],
        jaw_opening,
        grasp_pos,
        grasp_quat,
        cube[:, :3],
        cube[:, 3:7],
        box[:, :3],
        last_action,
    ], dim=1)

    assert obs.shape == (
        scene.num_envs, OBS_DIM
    )

    return obs


def action_targets(scene, actions):
    """Convert policy actions to joint targets."""

    assert actions.shape == (
        scene.num_envs, ACT_DIM
    )

    actions = actions.clamp(-1.0, 1.0)

    targets = scene.targets.clone()

    targets[:, :6] += (
        actions[:, :6]
        * scene.velocity[:6]
        / CONTROL_HZ
    )

    targets[:, :6] = torch.maximum(
        torch.minimum(
            targets[:, :6],
            scene.upper[:6]
        ),
        scene.lower[:6]
    )

    targets[:, 6:] = torch.where(
        actions[:, 6:7] >= 0,
        scene.upper[6:],
        scene.lower[6:]
    )

    return targets, actions
