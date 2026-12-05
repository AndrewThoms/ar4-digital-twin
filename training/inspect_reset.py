"""Inspect state indexing for independent world resets."""

import sys
sys.path.insert(0, "/work")

import inspect
import numpy as np
import newton

from training.scene import Scene
from training.resets import PickResetSampler

scene = Scene(num_envs=2, device="cpu")

model = scene.model

print("\n=== WORLD DIMENSIONS ===")

print("Coordinates per world:", scene.q_per_world)
print("DOFs per world:", scene.dof_per_world)
print("Targets per world:", scene.targets_per_world)

print("\n=== JOINT INDEX ARRAYS ===")

for name in [
    "joint_type",
    "joint_parent",
    "joint_child",
    "joint_q_start",
    "joint_qd_start",
    "joint_target_q_start",
    "joint_q",
    "joint_qd",
]:
    value = getattr(model, name, None)

    if hasattr(value, "numpy"):
        print(name, value.numpy())
    else:
        print(name, value)

print("\n=== SOLVER RESET METHODS ===")

for name in dir(scene.solver):

    if any(s in name.lower() for s in [
        "reset", "notify", "update"
    ]):

        method = getattr(scene.solver, name)

        if callable(method):
            try:
                print(name, inspect.signature(method))
            except Exception:
                print(name)

print("\n=== STATE ARRAYS ===")

for name in [
    "joint_q",
    "joint_qd",
    "body_q",
    "body_qd"
]:
    value = getattr(scene.state, name)
    print(name, value.shape)

print("\n=== RESET SAMPLING ===")

sampler = PickResetSampler(seed=0)

arm, cube, box = sampler.sample(4)

print("Home angles (deg):")
print(np.rad2deg(sampler.home))

print("\nRandomized arm angles (deg):")
print(np.rad2deg(arm))

print("\nCube poses:")
print(cube)

print("\nBox poses:")
print(box)

assert arm.shape == (4, 6)
assert cube.shape == (4, 7)
assert box.shape == (4, 7)

assert np.allclose(
    np.linalg.norm(cube[:, 3:], axis=1),
    1.0
)

assert np.all(
    cube[:, 1] * box[:, 1] <= 0
)

print("\nSUCCESS: Reset sampling passed.")
