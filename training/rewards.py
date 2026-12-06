"""Course-based pick reward calculation."""

import torch

from training.interface import (
    robot_velocities,
    grasp_pose,
    quat_rotate,
)
from training.predicates import pick_predicates
from training.scene import CONTROL_DT


def pick_reward(scene, actions, last_action):

    predicates = pick_predicates(scene)

    reaching = 1.0 - torch.tanh(
        predicates["distance"] / 0.1
    )

    # Fine positioning near the cube.
    distance = predicates["distance"]

    fine_position = 1.0 - torch.tanh(
        distance / 0.025
    )

    # Encourage downward gripper orientation.
    grasp_pos, grasp_quat = grasp_pose(scene)

    axis = torch.zeros_like(grasp_pos)
    axis[:, 2] = 1.0

    direction = quat_rotate(grasp_quat, axis)

    downward = (-direction[:, 2]).clamp(0.0, 1.0)

    proximity = 1.0 - torch.tanh(
        distance / 0.05
    )

    orientation = downward * proximity

    # Encourage both jaws to approach cube contact.
    gap_error = (
        predicates["left_gap"].abs()
        + predicates["right_gap"].abs()
    )

    contact_alignment = (
        1.0 - torch.tanh(gap_error / 0.01)
    ) * proximity * downward

    lifted = predicates["lifted"].float()
    holding = predicates["holding"].float()

    action_rate = (
        actions - last_action
    ).square().sum(dim=1)

    joint_vel = robot_velocities(
        scene
    ).square().sum(dim=1)

    reward = CONTROL_DT * (
        reaching
        + 3.0 * fine_position
        + 2.0 * orientation
        + 5.0 * contact_alignment
        + 15.0 * lifted
        + 20.0 * holding
        - 0.0001 * action_rate
        - 0.0001 * joint_vel
    )

    return reward, predicates


def place_reward(scene, actions, last_action):

    from training.predicates import place_predicates

    predicates = place_predicates(scene)

    distance = predicates["distance"]

    tracking_coarse = 1.0 - torch.tanh(
        distance / 0.3
    )

    tracking_fine = 1.0 - torch.tanh(
        distance / 0.05
    )

    release = predicates["release"].float()
    placed = predicates["placed"].float()

    action_rate = (
        actions - last_action
    ).square().sum(dim=1)

    joint_vel = robot_velocities(
        scene
    ).square().sum(dim=1)

    reward = CONTROL_DT * (
        16.0 * tracking_coarse
        + 5.0 * tracking_fine
        + 10.0 * release
        + 20.0 * placed
        - 0.0001 * action_rate
        - 0.0001 * joint_vel
    )

    return reward, predicates
