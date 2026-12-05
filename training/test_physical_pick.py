"""Controlled physical pick test before PPO training."""

import sys
sys.path.insert(0, "/work")

import numpy as np
import torch

from training.scene import Scene
from training.kinematics import (
    Kinematics,
    downward_rotation,
)
from training.interface import grasp_pose
from training.predicates import pick_predicates

scene = Scene(num_envs=1, device="cpu")

ik = Kinematics()

rotation = downward_rotation(np.pi)

cube_id = scene.body_indices["cube"]

x = 0.30
y = 0.0

def solve(z):

    result = ik.solve(
        [x, y, z],
        rotation
    )

    if not result["success"]:
        raise RuntimeError(
            f"IK failed at height {z}"
        )

    return result["q"]


# Start near the cube to shorten CPU testing.
approach = solve(0.060)
grasp = solve(0.016)
lift = solve(0.100)

cube = np.array([[
    x, y, 0.0125,
    0, 0, 0, 1
]], dtype=np.float32)

box = np.array([[
    0.30, -0.20, 0,
    0, 0, 0, 1
]], dtype=np.float32)

scene.reset_worlds(
    [0],
    approach.reshape(1, 6),
    cube,
    box
)

hold_count = 0
max_hold_count = 0
max_height = 0.0


def run_stage(name, arm, closed, steps):

    global hold_count
    global max_hold_count
    global max_height

    print("\n===", name, "===")

    arm = torch.as_tensor(
        arm,
        dtype=torch.float32,
        device=scene.device
    )

    for step in range(steps):

        targets = scene.targets.clone()

        # Respect the arm velocity limits.
        delta = arm - targets[:, :6]

        max_delta = (
            scene.velocity[:6] / 50.0
        )

        delta = torch.maximum(
            torch.minimum(
                delta, max_delta
            ),
            -max_delta
        )

        targets[:, :6] += delta

        targets[:, 6:] = (
            scene.lower[6:]
            if closed
            else scene.upper[6:]
        )

        scene.step(targets)

        predicates = pick_predicates(scene)

        poses = scene.body_poses()

        assert torch.isfinite(poses).all()

        cube_z = poses[
            0, cube_id, 2
        ].item()

        max_height = max(
            max_height, cube_z
        )

        if predicates["holding"][0].item():
            hold_count += 1
        else:
            hold_count = 0

        max_hold_count = max(
            max_hold_count,
            hold_count
        )

        if step % 10 == 0 or step == steps - 1:

            position, _ = grasp_pose(scene)

            jaws = scene.robot_positions()[
                0, 6:8
            ]

            print(
                f"Step {step+1:3d}:",
                f"grasp_z={position[0,2].item()*1000:.2f} mm,",
                f"cube_z={cube_z*1000:.2f} mm,",
                f"jaws={jaws.tolist()},",
                f"holding={predicates['holding'][0].item()},",
                f"left_gap={predicates['left_gap'][0].item()*1000:.2f} mm,",
                f"right_gap={predicates['right_gap'][0].item()*1000:.2f} mm"
            )


run_stage("Approach settling", approach, False, 15)

run_stage("Lower to cube", grasp, False, 40)

run_stage("Close jaws", grasp, True, 25)

run_stage("Lift cube", lift, True, 50)

run_stage("Hold cube", lift, True, 30)

print("\n=== FINAL RESULTS ===")

print(
    "Maximum cube center height (mm):",
    max_height * 1000
)

print(
    "Longest consecutive holding steps:",
    max_hold_count
)

print(
    "Longest holding duration (s):",
    max_hold_count / 50.0
)

if max_hold_count >= 25:
    print("SUCCESS: Physical pick passed.")
else:
    print("FAIL: Physical pick not yet verified.")
    sys.exit(1)
