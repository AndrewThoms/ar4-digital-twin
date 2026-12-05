"""Course-based pick reward calculation."""

import torch

from training.interface import robot_velocities
from training.predicates import pick_predicates
from training.scene import CONTROL_DT


def pick_reward(scene, actions, last_action):

    predicates = pick_predicates(scene)

    reaching = 1.0 - torch.tanh(
        predicates["distance"] / 0.1
    )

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
