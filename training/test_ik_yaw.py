"""Find reachable downward-facing grasp orientations."""

import sys
sys.path.insert(0, "/work")

import numpy as np

from training.kinematics import (
    Kinematics,
    downward_rotation
)

ik = Kinematics()

targets = [
    ("Pick reset", [0.30, 0.00, 0.20]),
    ("Approach", [0.35, 0.05, 0.10]),
    ("Low grasp", [0.40, 0.10, 0.0125]),
    ("Place approach", [0.35, -0.10, 0.15]),
]

yaw_angles = [0, 90, 180, 270]

passed = 0

for name, position in targets:

    print("\n===", name, "===")

    solutions = []

    for yaw in yaw_angles:

        result = ik.solve(
            position,
            downward_rotation(
                np.deg2rad(yaw)
            )
        )

        q = result["q"]

        margin = np.min(
            np.minimum(
                q - ik.lower,
                ik.upper - q
            )
        )

        print(
            f"Yaw {yaw:3d} deg:",
            f"position={result['position_error']*1000:.4f} mm,",
            f"orientation={np.rad2deg(result['orientation_error']):.4f} deg,",
            f"margin={np.rad2deg(margin):.2f} deg,",
            "PASS" if result["success"] else "FAIL"
        )

        if result["success"]:
            solutions.append(
                (margin, yaw, q)
            )

    if solutions:

        margin, yaw, q = max(
            solutions,
            key=lambda item: item[0]
        )

        print("Selected yaw:", yaw)
        print("Joint angles (deg):", np.rad2deg(q))
        print("Joint limit margin (deg):", np.rad2deg(margin))

        passed += 1

    else:
        print("No acceptable solution")

print(f"\nReachable targets: {passed}/{len(targets)}")
