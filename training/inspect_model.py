"""Inspect the validated Newton model for PPO integration."""

import sys
sys.path.insert(0, "/work")

import newton
import warp as wp

from twin.build import build

wp.init()

builder = newton.ModelBuilder()
build(builder)

model = builder.finalize(device="cpu")

print("\n=== MODEL COUNTS ===")

for name in [
    "body_count",
    "joint_count",
    "joint_coord_count",
    "joint_dof_count",
    "shape_count",
    "world_count",
]:
    print(name, getattr(model, name, None))

print("\n=== BODY LABELS ===")
print(builder.body_label)

print("\n=== JOINT LABELS ===")
print(builder.joint_label)

print("\n=== JOINT ARRAYS ===")

for name in [
    "joint_q",
    "joint_qd",
    "joint_q_start",
    "joint_qd_start",
    "joint_target_q_start",
    "joint_target_q",
    "joint_target_mode",
    "joint_target_ke",
    "joint_target_kd",
    "joint_limit_lower",
    "joint_limit_upper",
    "joint_effort_limit",
    "joint_velocity_limit",
    "joint_parent",
    "joint_child",
]:
    value = getattr(model, name, None)

    if hasattr(value, "numpy"):
        print(name, value.numpy())
    else:
        print(name, value)

print("\n=== BODY TRANSFORMS ===")

state = model.state()

newton.eval_fk(
    model,
    model.joint_q,
    model.joint_qd,
    state
)

for label, transform in zip(
    builder.body_label,
    state.body_q.numpy()
):
    print(label, transform)

print("\n=== SHAPE CONFIGURATION ===")
print(newton.ModelBuilder.ShapeConfig())

print("\n=== JOINT TARGET MODES ===")

for mode in newton.JointTargetMode:
    print(mode.name, mode.value)

print("\n=== REPLICATED MODEL ===")

replicated = newton.ModelBuilder()

replicated.replicate(
    builder,
    world_count=4
)

multi = replicated.finalize(device="cpu")

print("Worlds:", multi.world_count)
print("Bodies:", multi.body_count)
print("Joints:", multi.joint_count)
print("Shapes:", multi.shape_count)

print("\nModel inspection complete.")
