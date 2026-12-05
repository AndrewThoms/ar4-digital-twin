"""Smoke test for parallel AR4 task physics."""

import sys
import time

sys.path.insert(0, "/work")

import torch
import numpy as np
import warp as wp

from training.scene import Scene
from twin_tools import task

wp.init()

scene = Scene(
    num_envs=4,
    device="cpu"
)

model = scene.model

print("\n=== SCENE COUNTS ===")
print("Worlds:", model.world_count)
print("Bodies:", model.body_count)
print("Joints:", model.joint_count)
print("Shapes:", model.shape_count)

assert model.world_count == 4
assert model.body_count == 48

print("\n=== BODY INDEX MAP ===")
print(scene.body_indices)

print("\n=== OBJECT MASSES ===")

masses = model.body_mass.numpy().reshape(
    4, scene.bodies_per_world
)

cube = scene.body_indices["cube"]
box = scene.body_indices["box"]

print("Cube:", masses[:, cube])
print("Box:", masses[:, box])

assert np.allclose(
    masses[:, cube],
    task.CUBE_MASS,
    atol=1e-6
)

assert np.allclose(
    masses[:, box],
    task.BOX_MASS,
    atol=1e-6
)

print("\n=== CONTROL LIMITS ===")
print("Lower:", scene.lower)
print("Upper:", scene.upper)

print("\n=== INITIAL ROBOT POSITIONS ===")
print(scene.robot_positions())

targets = scene.targets.clone()

# Command a small J1 rotation.
targets[:, 0] = 0.10

# Close both jaws partway.
targets[:, 6:] *= 0.5

start = time.perf_counter()

print("\n=== PHYSICS TEST ===")

for step in range(50):

    scene.step(targets)

    poses = scene.body_poses()
    positions = scene.robot_positions()

    assert torch.isfinite(poses).all()
    assert torch.isfinite(positions).all()

    if (step + 1) % 10 == 0:

        print(
            f"Step {step + 1}:",
            "J1 =", positions[0, 0].item(),
            "JAW1 =", positions[0, 6].item(),
            "cube z =", poses[0, cube, 2].item()
        )

elapsed = time.perf_counter() - start

print("\n=== FINAL ROBOT POSITIONS ===")
print(scene.robot_positions())

print("\n=== FINAL CUBE POSITIONS ===")
print(scene.body_poses()[:, cube, :3])

print("\n=== FINAL BOX POSITIONS ===")
print(scene.body_poses()[:, box, :3])

print("\nElapsed wall time:", elapsed)
print("Simulated time: 1.0 second")

print("\nSUCCESS: Parallel scene remained finite.")
