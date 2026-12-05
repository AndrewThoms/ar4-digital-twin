"""Vectorized Newton environment for PPO place training."""

import torch
import warp as wp

from tensordict import TensorDict
from rsl_rl.env import VecEnv

from twin_tools import task
from twin_tools.skill import (
    OBS_DIM,
    ACT_DIM,
    CONTROL_HZ,
)

from training.scene import Scene
from training.resets import PlaceResetSampler

from training.interface import (
    observations,
    action_targets,
    robot_velocities,
)

from training.rewards import place_reward


class PlaceEnv(VecEnv):

    def __init__(
        self,
        num_envs=4,
        device="cpu",
        seed=0
    ):

        self.num_envs = num_envs
        self.device = torch.device(device)

        self.num_actions = ACT_DIM
        self.num_obs = OBS_DIM

        self.max_episode_length = int(
            task.ACTION_TIMEOUT_S * CONTROL_HZ
        )

        self.hold_steps = int(
            task.HOLD_S * CONTROL_HZ
        )

        self.cfg = {
            "num_envs": num_envs,
            "seed": seed,
        }

        self.scene = Scene(
            num_envs=num_envs,
            device=device
        )

        self.sampler = PlaceResetSampler(
            seed=seed
        )

        self.episode_length_buf = torch.zeros(
            num_envs,
            dtype=torch.long,
            device=self.device
        )

        self.hold_count = torch.zeros_like(
            self.episode_length_buf
        )

        self.last_action = torch.zeros(
            num_envs,
            ACT_DIM,
            device=self.device
        )

        self.episode_reward = torch.zeros(
            num_envs,
            device=self.device
        )

        self.reset_idx(
            torch.arange(
                num_envs,
                device=self.device
            )
        )

    def reset_idx(self, env_ids):

        if env_ids.numel() == 0:
            return

        arm, cube, box = self.sampler.sample(
            env_ids.numel()
        )

        self.scene.reset_worlds(
            env_ids,
            arm,
            cube,
            box,
            jaw_opening=0.014
        )

        self.scene.set_world_gravity(
            env_ids, enabled=False
        )

        self.episode_length_buf[env_ids] = 0
        self.hold_count[env_ids] = 0
        self.last_action[env_ids] = 0
        self.episode_reward[env_ids] = 0

    def get_observations(self):

        obs = observations(
            self.scene,
            self.last_action
        )

        return TensorDict(
            {"policy": obs},
            batch_size=[self.num_envs],
            device=self.device
        )

    @torch.no_grad()
    def step(self, actions):

        actions = actions.to(self.device)

        bad_action = ~torch.isfinite(
            actions
        ).all(dim=1)

        actions = torch.nan_to_num(
            actions,
            nan=0.0,
            posinf=0.0,
            neginf=0.0
        )

        targets, clipped = action_targets(
            self.scene,
            actions
        )

        # First 20 steps initialize and settle the grasp.
        settling = self.episode_length_buf < 20

        enable_gravity = torch.nonzero(
            self.episode_length_buf == 10,
            as_tuple=False
        ).flatten()

        self.scene.set_world_gravity(
            enable_gravity, enabled=True
        )

        # Hold the arm stationary during initialization.
        targets[settling, :6] = (
            self.scene.targets[settling, :6]
        )

        # Close gradually before applying full grip force.
        closing = self.episode_length_buf < 10

        progress = (
            self.episode_length_buf[closing].float()
            + 1.0
        ) / 10.0

        targets[closing, 6:] = (
            0.014 * (1.0 - progress[:, None])
        )

        targets[settling & ~closing, 6:] = 0.0

        clipped[settling] = 0.0

        self.scene.step(targets)

        self.episode_length_buf += 1

        reward, predicates = place_reward(
            self.scene,
            clipped,
            self.last_action
        )

        reward[settling] = 0.0

        self.last_action.copy_(clipped)

        poses = self.scene.body_poses()

        cube = poses[
            :, self.scene.body_indices["cube"]
        ]

        finite = (
            torch.isfinite(poses)
            .flatten(1).all(dim=1)
            & torch.isfinite(
                self.scene.robot_positions()
            ).all(dim=1)
            & torch.isfinite(
                robot_velocities(self.scene)
            ).all(dim=1)
            & torch.isfinite(reward)
        )

        body_vel = wp.to_torch(
            self.scene.state.body_qd
        ).reshape(self.num_envs, -1)

        finite &= torch.isfinite(
            body_vel
        ).all(dim=1)

        holding = (
            predicates["placed"] & ~settling
            & finite
        )

        self.hold_count = torch.where(
            holding,
            self.hold_count + 1,
            torch.zeros_like(self.hold_count)
        )

        success = (
            self.hold_count >= self.hold_steps
        )

        timeout = (
            self.episode_length_buf
            >= self.max_episode_length
        )

        escaped = (
            torch.linalg.vector_norm(
                cube[:, :3],
                dim=1
            ) > 1.0
        )

        failed = (
            ~finite | escaped | bad_action
        )

        success &= ~failed

        dones = (
            success | timeout | failed
        )

        reward = torch.where(
            failed,
            torch.zeros_like(reward),
            reward
        )

        self.episode_reward += reward

        done_ids = torch.nonzero(
            dones,
            as_tuple=False
        ).flatten()

        extras = {
            "time_outs": (
                (timeout | success)
                & ~failed
            ),
            "log": {
                "Place/placed": (
                    holding.float().mean()
                ),
                "Place/inside": (
                    predicates["inside"]
                    .float().mean()
                ),
                "Place/success": (
                    success.float().mean()
                ),
                "Place/failed": (
                    failed.float().mean()
                ),
                "Place/nonfinite": (
                    (~finite).float().mean()
                ),
                "Place/reward": reward.mean(),
            },
        }

        if done_ids.numel() > 0:

            extras["log"][
                "Episode/success_rate"
            ] = success[done_ids].float().mean()

            extras["log"][
                "Episode/length"
            ] = self.episode_length_buf[
                done_ids
            ].float().mean()

            extras["log"][
                "Episode/reward"
            ] = self.episode_reward[
                done_ids
            ].mean()

            self.reset_idx(done_ids)

        return (
            self.get_observations(),
            reward,
            dones,
            extras
        )
