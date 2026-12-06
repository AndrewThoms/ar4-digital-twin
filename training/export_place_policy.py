"""Export a trained PPO place checkpoint as a TorchScript skill."""

import argparse
import sys
from pathlib import Path

sys.path.insert(
    0, str(Path(__file__).resolve().parents[1])
)

import torch

from rsl_rl.runners import OnPolicyRunner
from twin_tools.skill import check_skill

from training.place_env import PlaceEnv
from training.ppo_config import make_config


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--checkpoint", required=True
    )

    parser.add_argument(
        "--output", required=True
    )

    args = parser.parse_args()

    checkpoint = Path(args.checkpoint).resolve()
    output = Path(args.output).resolve()

    if not checkpoint.is_file():
        raise FileNotFoundError(checkpoint)

    output.parent.mkdir(
        parents=True, exist_ok=True
    )

    env = PlaceEnv(
        num_envs=1,
        device="cpu",
        seed=0
    )

    runner = OnPolicyRunner(
        env,
        make_config(),
        log_dir=None,
        device="cpu"
    )

    print("\n=== LOAD CHECKPOINT ===")

    runner.load(
        str(checkpoint),
        map_location="cpu"
    )

    print("\n=== EXPORT TORCHSCRIPT ===")

    runner.export_policy_to_jit(
        str(output.parent),
        filename=output.name
    )

    print("Exported:", output)

    print("\n=== TEST EXPORTED POLICY ===")

    policy = torch.jit.load(
        str(output),
        map_location="cpu"
    )

    policy.eval()

    obs = env.get_observations()["policy"]

    with torch.no_grad():
        actions = policy(obs)

    print("Observation shape:", obs.shape)
    print("Action shape:", actions.shape)
    print("Actions:", actions)

    assert actions.shape == (1, 7)
    assert torch.isfinite(actions).all()

    print("\n=== COURSE SKILL VALIDATION ===")

    errors = check_skill(output)

    if errors:
        for error in errors:
            print(error)

        raise RuntimeError(
            "Course skill validation failed"
        )

    print("Validation findings: 0")
    print("\nSUCCESS: TorchScript skill export passed.")


if __name__ == "__main__":
    main()
