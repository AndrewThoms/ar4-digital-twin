"""Verify representative AR4 grasp poses."""

import sys
sys.path.insert(0, "/work")

import numpy as np

from training.kinematics import (
    Kinematics,
    GRASP_OFFSET,
    downward_rotation
)

ik = Kinematics()

print("Grasp offset:", GRASP_OFFSET, "m")

print("\n=== ZERO JOINT FORWARD KINEMATICS ===")
print(ik.forward(np.zeros(6)))

targets = [
    ("Pick reset", [0.30, 0.00, 0.20]),
    ("Approach", [0.35, 0.05, 0.10]),
    ("Low grasp", [0.40, 0.10, 0.0125]),
    ("Place approach", [0.35, -0.10, 0.15]),
]

passed = 0

for name, position in targets:

    print("\n===", name, "===")

    result = ik.solve(
        position,
        downward_rotation()
    )

    q = result["q"]

    print("Target:", position)
    print("Actual:", ik.forward(q)[:3, 3])
    print("Joint angles (deg):", np.rad2deg(q))

    print(
        "Position error (mm):",
        result["position_error"] * 1000
    )

    print(
        "Orientation error (deg):",
        np.rad2deg(
            result["orientation_error"]
        )
    )

    print(
        "Result:",
        "PASS" if result["success"] else "FAIL"
    )

    assert np.all(q >= ik.lower - 1e-8)
    assert np.all(q <= ik.upper + 1e-8)

    passed += int(result["success"])

print(f"\nIK tests passed: {passed}/{len(targets)}")
