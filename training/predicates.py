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
