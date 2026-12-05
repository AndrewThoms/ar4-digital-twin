"""Minimal physical test of place grasp initialization."""

import torch

from training.place_env import PlaceEnv
from training.predicates import pick_predicates

env = PlaceEnv(
    num_envs=4,
    device="cpu",
    seed=0
)

actions = torch.zeros((4, 7))

# Keep jaws closed after initialization.
actions[:, 6] = -1.0

for i in range(30):

    obs, reward, dones, extras = env.step(actions)

    if i + 1 in [10, 20, 30]:

        p = pick_predicates(env.scene)

        print(
            "Step:", i + 1,
            "Holding:", p["holding"].tolist(),
            "Lifted:", p["lifted"].tolist(),
            "Finite:", bool(
                torch.isfinite(obs["policy"]).all()
            ),
            flush=True
        )

print("Place reset test completed.")
