"""Forward and inverse kinematics for the AR4 grasp frame."""

import numpy as np

from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation

from twin_tools import dh
from twin_tools.kdb import si

from twin.build import (
    GRIPPER_MOUNT_Z,
    JAW_REST_Z,
    FINGER_START_Z,
    FINGER_HEIGHT,
)


GRASP_OFFSET = (
    GRIPPER_MOUNT_Z
    + JAW_REST_Z
    + FINGER_START_Z
    + FINGER_HEIGHT / 2
)


class Kinematics:

    def __init__(self):

        pages = [
            f"joints/j{n}.md"
            for n in range(1, 7)
        ]

        self.rows = [
            dh.row(page)
            for page in pages
        ]

        self.lower = np.array([
            si(page, "lower_limit")
            for page in pages
        ])

        self.upper = np.array([
            si(page, "upper_limit")
            for page in pages
        ])

        self.tool = np.eye(4)
        self.tool[2, 3] = GRASP_OFFSET

    def forward(self, q):
        """World transform of the grasp frame."""

        return dh.frames(
            self.rows, q
        )[-1] @ self.tool

    def solve(self, position, rotation, initial=None):
        """Solve a target grasp pose within joint limits."""

        position = np.asarray(position)
        rotation = np.asarray(rotation)

        def residual(q):

            actual = self.forward(q)

            position_error = (
                actual[:3, 3] - position
            )

            rotation_error = Rotation.from_matrix(
                rotation.T @ actual[:3, :3]
            ).as_rotvec()

            return np.concatenate([
                position_error,
                0.1 * rotation_error
            ])

        seeds = []

        if initial is not None:
            seeds.append(np.asarray(initial))

        seeds.extend([
            np.zeros(6),
            (self.lower + self.upper) / 2
        ])

        rng = np.random.default_rng(42)

        seeds.extend(
            rng.uniform(
                self.lower,
                self.upper,
                size=(20, 6)
            )
        )

        best = None
        best_error = np.inf

        for seed in seeds:

            seed = np.clip(
                seed,
                self.lower + 1e-8,
                self.upper - 1e-8
            )

            result = least_squares(
                residual,
                seed,
                bounds=(self.lower, self.upper),
                max_nfev=300,
                ftol=1e-10,
                xtol=1e-10,
                gtol=1e-10
            )

            error = np.linalg.norm(
                residual(result.x)
            )

            if error < best_error:
                best = result.x.copy()
                best_error = error

            if error < 1e-6:
                break

        actual = self.forward(best)

        position_error = np.linalg.norm(
            actual[:3, 3] - position
        )

        orientation_error = Rotation.from_matrix(
            rotation.T @ actual[:3, :3]
        ).magnitude()

        return {
            "q": best,
            "position_error": position_error,
            "orientation_error": orientation_error,
            "success": (
                position_error < 0.001
                and orientation_error < np.deg2rad(1)
            )
        }


def downward_rotation(yaw=0.0):
    """Gripper local positive Z points toward the table."""

    return Rotation.from_euler(
        "z", yaw
    ).as_matrix() @ np.diag([
        1.0, -1.0, -1.0
    ])
