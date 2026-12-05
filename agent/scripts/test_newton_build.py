"""Verify initial AR4 Newton model construction."""

import sys
from pathlib import Path

import numpy as np
import newton
import warp as wp

sys.path.insert(0, "/work")

from twin.build import build, build_gripper

wp.init()

print("\n=== COMPLETE AR4 ===")

builder = newton.ModelBuilder()

build(builder)

print("Bodies:", builder.body_count)
print("Joints:", builder.joint_count)
print("Shapes:", builder.shape_count)

assert builder.body_count == 10
assert builder.joint_count == 10

model = builder.finalize(device="cpu")

print("\n=== BODY MASSES ===")

masses = model.body_mass.numpy()

for label, mass in zip(builder.body_label, masses):
    print(f"{label:20s} {mass:.6f} kg")

print("Total mass:", float(np.sum(masses)), "kg")

assert np.all(np.isfinite(masses))
assert np.all(masses > 0)

print("\n=== JOINT LABELS ===")

for label in builder.joint_label:
    print(label)

print("\n=== STANDALONE GRIPPER ===")

gripper_builder = newton.ModelBuilder()

grasp = build_gripper(gripper_builder)

assert gripper_builder.body_count == 3
assert gripper_builder.joint_count == 3

gripper_model = gripper_builder.finalize(
    device="cpu"
)

print("Bodies:", gripper_builder.body_count)
print("Joints:", gripper_builder.joint_count)
print("Grasp frame:", grasp)

print("\nSUCCESS: Both Newton models constructed.")
