"""Verify independent randomized physics resets."""

import sys
sys.path.insert(0, "/work")

import numpy as np
import torch
import warp as wp

from training.scene import Scene
from training.resets import PickResetSampler

wp.init()

scene = Scene(
    num_envs=4,
    device="cpu"
)

sampler = PickResetSampler(seed=0)

cube_id = scene.body_indices["cube"]
box_id = scene.body_indices["box"]

print("\n=== INITIAL RANDOMIZED RESET ===")

arm, cube, box = sampler.sample(4)

scene.reset_worlds(
    [0, 1, 2, 3],
    arm,
    cube,
    box
)

positions = scene.robot_positions()
poses = scene.body_poses()

assert np.allclose(
    positions[:, :6].cpu().numpy(),
    arm,
    atol=1e-6
)

assert np.allclose(
    poses[:, cube_id].cpu().numpy(),
    cube,
    atol=1e-6
)

assert np.allclose(
    poses[:, box_id].cpu().numpy(),
    box,
    atol=1e-6
)

print("Initial reset: PASS")

print("\n=== PHYSICS AFTER RESET ===")

for step in range(10):

    scene.step(scene.targets.clone())

    assert torch.isfinite(
        scene.body_poses()
    ).all()

print("Physics remained finite.")

print("\n=== SELECTIVE RESET ===")

before_q = wp.to_torch(
    scene.state.joint_q
).reshape(4, -1).clone()

before_qd = wp.to_torch(
    scene.state.joint_qd
).reshape(4, -1).clone()

before_poses = scene.body_poses().clone()

arm, cube, box = sampler.sample(2)

scene.reset_worlds(
    [0, 2],
    arm,
    cube,
    box
)

after_q = wp.to_torch(
    scene.state.joint_q
).reshape(4, -1)

after_qd = wp.to_torch(
    scene.state.joint_qd
).reshape(4, -1)

after_poses = scene.body_poses()

for i in [1, 3]:

    assert torch.allclose(
        before_q[i],
        after_q[i],
        atol=1e-6
    )

    assert torch.allclose(
        before_qd[i],
        after_qd[i],
        atol=1e-6
    )

    assert torch.allclose(
        before_poses[i],
        after_poses[i],
        atol=1e-6
    )

    print(f"World {i}: preserved")

for row, i in enumerate([0, 2]):

    assert np.allclose(
        after_q[i, :6].cpu().numpy(),
        arm[row],
        atol=1e-6
    )

    assert np.allclose(
        after_poses[i, cube_id].cpu().numpy(),
        cube[row],
        atol=1e-6
    )

    assert np.allclose(
        after_poses[i, box_id].cpu().numpy(),
        box[row],
        atol=1e-6
    )

    assert torch.all(
        after_qd[i] == 0
    )

    print(f"World {i}: reset correctly")

print("\n=== PHYSICS AFTER SELECTIVE RESET ===")

for step in range(25):

    scene.step(scene.targets.clone())

    assert torch.isfinite(
        scene.body_poses()
    ).all()

    assert torch.isfinite(
        scene.robot_positions()
    ).all()

print("\nFinal cube positions:")
print(scene.body_poses()[:, cube_id, :3])

print("\nFinal robot positions:")
print(scene.robot_positions())

print("\nSUCCESS: Independent world resets passed.")
