"""Train the AR4 pick skill using PPO."""

import argparse
import sys
from pathlib import Path

sys.path.insert(
    0, str(Path(__file__).resolve().parents[1])
)

import torch
import numpy as np

from rsl_rl.runners import OnPolicyRunner

from training.place_env import PlaceEnv
from training.ppo_config import make_config


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--num-envs", type=int, default=4096
    )

    parser.add_argument(
        "--device", default="cuda:0"
    )

    parser.add_argument(
        "--iterations", type=int, default=400
    )

    parser.add_argument(
        "--seed", type=int, default=0
    )

    parser.add_argument(
        "--log-dir", default=None
    )

    parser.add_argument(
        "--resume", default=None
    )

    args = parser.parse_args()

    torch.manual_seed(args.seed)
    np.random.seed(args.seed)

    if args.device.startswith("cuda"):
        if not torch.cuda.is_available():
            raise RuntimeError("CUDA unavailable")

    log_dir = Path(
        args.log_dir
        or f"logs/ppo/place_seed_{args.seed}"
    ).resolve()

    log_dir.mkdir(
        parents=True, exist_ok=True
    )

    print("\n=== PPO TRAINING ===")
    print("Device:", args.device)
    print("Environments:", args.num_envs)
    print("Iterations:", args.iterations)
    print("Seed:", args.seed)
    print("Log directory:", log_dir)

    env = PlaceEnv(
        num_envs=args.num_envs,
        device=args.device,
        seed=args.seed
    )

    cfg = make_config(
        seed=args.seed,
        iterations=args.iterations
    )

    runner = OnPolicyRunner(
        env,
        cfg,
        log_dir=str(log_dir),
        device=args.device
    )

    if args.resume:
        print("Resuming:", args.resume)
        runner.load(args.resume)

    runner.learn(
        num_learning_iterations=args.iterations,
        init_at_random_ep_len=False
    )

    print("\nSUCCESS: PPO training completed.")


if __name__ == "__main__":
    main()
