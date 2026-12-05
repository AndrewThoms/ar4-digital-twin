"""Smoke test the complete PPO vector environment."""

import sys
sys.path.insert(0, "/work")

import torch

from training.pick_env import PickEnv

torch.manual_seed(0)

env = PickEnv(
    num_envs=4,
    device="cpu",
    seed=0
)

print("\n=== ENVIRONMENT CONFIGURATION ===")

print("Environments:", env.num_envs)
print("Observations:", env.num_obs)
print("Actions:", env.num_actions)
print("Episode steps:", env.max_episode_length)
print("Holding steps:", env.hold_steps)

assert env.max_episode_length == 250
assert env.hold_steps == 25

obs = env.get_observations()

assert obs["policy"].shape == (4, 37)
assert torch.isfinite(obs["policy"]).all()

print("\n=== AUTOMATIC RESET TEST ===")

# Shorten episodes for CPU testing only.
env.max_episode_length = 10

# Stagger the termination times.
env.episode_length_buf[:] = torch.tensor(
    [0, 3, 6, 9]
)

completed = 0

for step in range(12):

    actions = (
        torch.rand(4, 7) * 2 - 1
    ) * 0.2

    # Keep jaws open during this smoke test.
    actions[:, 6] = 1.0

    obs, rewards, dones, extras = env.step(
        actions
    )

    assert obs["policy"].shape == (4, 37)
    assert rewards.shape == (4,)
    assert dones.shape == (4,)

    assert torch.isfinite(
        obs["policy"]
    ).all()

    assert torch.isfinite(rewards).all()

    if dones.any():

        ids = torch.nonzero(
            dones
        ).flatten()

        completed += ids.numel()

        assert torch.all(
            env.episode_length_buf[ids] == 0
        )

        assert torch.all(
            env.last_action[ids] == 0
        )

        assert torch.all(
            extras["time_outs"][ids]
        )

        print(
            "Step", step + 1,
            "reset worlds:", ids.tolist()
        )

print("\nCompleted episodes:", completed)

assert completed >= 4

print("\nFinal observation shape:")
print(obs["policy"].shape)

print("\nFinal rewards:")
print(rewards)

print("\nSUCCESS: PPO pick environment passed.")
