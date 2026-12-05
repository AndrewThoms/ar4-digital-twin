"""Combined policy interface and reward smoke test."""

import sys
sys.path.insert(0, "/work")

import torch
import numpy as np

from training.scene import Scene
from training.resets import PickResetSampler
from training.kinematics import Kinematics

from training.interface import (
    observations,
    action_targets,
    grasp_pose,
)

from training.rewards import pick_reward

scene = Scene(num_envs=4, device="cpu")

sampler = PickResetSampler(seed=0)

arm, cube, box = sampler.sample(4)

scene.reset_worlds(
    [0, 1, 2, 3],
    arm,
    cube,
    box
)

last_action = torch.zeros(4, 7)

print("\n=== OBSERVATIONS ===")

obs = observations(scene, last_action)

print("Shape:", obs.shape)
print("Data type:", obs.dtype)
print("First observation:", obs[0])

assert obs.shape == (4, 37)
assert obs.dtype == torch.float32
assert torch.isfinite(obs).all()

print("\n=== GRASP FRAME VALIDATION ===")

ik = Kinematics()

grasp, quat = grasp_pose(scene)

expected = np.array([
    ik.forward(q)[:3, 3]
    for q in arm
])

error = np.linalg.norm(
    grasp.cpu().numpy() - expected,
    axis=1
)

print("Grasp position errors (mm):", error * 1000)

assert error.max() < 0.0001

print("\n=== ACTION PROCESSING ===")

actions = torch.zeros(4, 7)

actions[:, 0] = 2.0
actions[:, 6] = -1.0

targets, clipped = action_targets(
    scene, actions
)

print("Clipped actions:", clipped[0])
print("Target change:", targets[0] - scene.targets[0])

assert torch.all(clipped[:, 0] == 1)
assert torch.all(targets[:, 6:] == 0)

print("\n=== REWARD AND PREDICATES ===")

reward, predicates = pick_reward(
    scene, clipped, last_action
)

print("Rewards:", reward)

for name, value in predicates.items():
    print(name, value)

assert reward.shape == (4,)
assert torch.isfinite(reward).all()
assert not predicates["holding"].any()
assert not predicates["lifted"].any()

print("\n=== COMBINED PHYSICS TEST ===")

for step in range(10):

    actions = torch.zeros(4, 7)
    actions[:, 0] = 0.1

    targets, clipped = action_targets(
        scene, actions
    )

    scene.step(targets)

    reward, predicates = pick_reward(
        scene, clipped, last_action
    )

    last_action = clipped.clone()

    obs = observations(
        scene, last_action
    )

    assert torch.isfinite(obs).all()
    assert torch.isfinite(reward).all()

print("Final rewards:", reward)

print("\nSUCCESS: Policy interface and reward test passed.")
