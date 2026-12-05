"""Randomized initial conditions for pick training."""

import numpy as np

from twin_tools import task

from training.kinematics import (
    Kinematics,
    downward_rotation
)


class PickResetSampler:

    def __init__(self, seed=0):

        self.rng = np.random.default_rng(seed)
        self.ik = Kinematics()

        result = self.ik.solve(
            [0.30, 0.0, 0.20],
            downward_rotation(np.pi)
        )

        if not result["success"]:
            raise RuntimeError(
                "Pick home IK failed"
            )

        self.home = result["q"]

    def sample(self, n):

        arm = self.home + self.rng.uniform(
            -0.1, 0.1, size=(n, 6)
        )

        arm = np.clip(
            arm,
            self.ik.lower,
            self.ik.upper
        )

        cube, box = task.sample_placements(
            self.rng, n
        )

        cube_pose = np.zeros(
            (n, 7), dtype=np.float32
        )

        cube_pose[:, :2] = cube[:, :2]

        cube_pose[:, 2] = (
            task.TABLE_Z + task.CUBE_EDGE / 2
        )

        cube_pose[:, 5] = np.sin(
            cube[:, 2] / 2
        )

        cube_pose[:, 6] = np.cos(
            cube[:, 2] / 2
        )

        box_pose = np.zeros(
            (n, 7), dtype=np.float32
        )

        box_pose[:, :2] = box
        box_pose[:, 2] = task.TABLE_Z
        box_pose[:, 6] = 1.0

        return (
            arm.astype(np.float32),
            cube_pose,
            box_pose
        )
