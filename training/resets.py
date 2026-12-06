"""Randomized initial conditions for pick training."""

import numpy as np
import os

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

        self.curriculum = (
            os.getenv("AR4_PICK_CURRICULUM", "0") == "1"
        )

        if self.curriculum:

            self.bank = []

            for x in [0.25, 0.30, 0.35]:
                for y in [-0.15, 0.0, 0.15]:
                    for yaw in [np.pi / 2, np.pi]:

                        result = self.ik.solve(
                            [x, y, task.TABLE_Z + 0.035],
                            downward_rotation(yaw)
                        )

                        if result["success"]:
                            self.bank.append(
                                (result["q"], x, y, yaw)
                            )

            if not self.bank:
                raise RuntimeError(
                    "No valid curriculum poses"
                )

            print(
                f"Pick curriculum: {len(self.bank)} poses",
                flush=True
            )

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

        if self.curriculum:

            ids = self.rng.integers(
                0, len(self.bank), size=n
            )

            for i, idx in enumerate(ids):

                q, x, y, yaw = self.bank[idx]

                arm[i] = q + self.rng.uniform(
                    -0.005, 0.005, size=6
                )

                cube[i] = [x, y, yaw]

            arm = np.clip(
                arm,
                self.ik.lower,
                self.ik.upper
            )

            box[:, 1] = np.where(
                cube[:, 1] > 0,
                -np.abs(box[:, 1]),
                np.abs(box[:, 1])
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


class PlaceResetSampler:
    """Precomputed randomized holding poses for place training."""

    def __init__(self, seed=0):

        self.rng = np.random.default_rng(seed)
        self.ik = Kinematics()
        self.poses = []

        from scipy.spatial.transform import Rotation

        for x in [0.25, 0.30, 0.35]:
            for y in [-0.15, 0.0, 0.15]:
                for z in [0.0345, 0.08, 0.14, 0.20]:
                    for yaw in [np.pi / 2, np.pi]:

                        result = self.ik.solve(
                            [x, y, z],
                            downward_rotation(yaw)
                        )

                        if not result["success"]:
                            continue

                        q = result["q"]
                        frame = self.ik.forward(q)

                        cube = np.zeros(7)
                        cube[:3] = frame[:3, 3]
                        cube[3:] = Rotation.from_euler(
                            "z", yaw
                        ).as_quat()

                        self.poses.append((q, cube))

        if not self.poses:
            raise RuntimeError("No valid place IK poses")

        self.arms = np.array(
            [p[0] for p in self.poses],
            dtype=np.float32
        )

        self.cubes = np.array(
            [p[1] for p in self.poses],
            dtype=np.float32
        )

        print(
            f"Place reset bank: {len(self.poses)} poses",
            flush=True
        )

    def sample(self, n):

        ids = self.rng.integers(
            0, len(self.poses), size=n
        )

        arm = self.arms[ids].copy()
        cube = self.cubes[ids].copy()

        box = np.zeros((n, 7), dtype=np.float32)

        box[:, 0] = self.rng.uniform(
            *task.BOX_X, size=n
        )

        side = np.where(
            cube[:, 1] > 0, -1.0, 1.0
        )

        box[:, 1] = side * self.rng.uniform(
            *task.BOX_ABS_Y, size=n
        )

        box[:, 2] = task.TABLE_Z
        box[:, 6] = 1.0

        return arm, cube, box
