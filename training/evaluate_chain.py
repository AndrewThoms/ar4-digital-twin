"""Combined pick-and-place practice evaluation."""

import argparse
import json
import os
from pathlib import Path

import torch
import warp as wp

from twin_tools import task
from twin_tools.skill import (
    load_skill,
    CONTROL_HZ,
    ACT_DIM,
)

from training.scene import Scene
from training.resets import PickResetSampler
from training.interface import (
    observations,
    action_targets,
)
from training.predicates import (
    pick_predicates,
    place_predicates,
)


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument("--pick", required=True)
    parser.add_argument("--place", required=True)
    parser.add_argument("--output", required=True)

    parser.add_argument(
        "--num-envs",
        type=int,
        default=task.EVAL_EPISODES
    )

    parser.add_argument(
        "--device", default="cuda:0"
    )

    args = parser.parse_args()

    os.environ["AR4_PICK_CURRICULUM"] = "0"

    n = args.num_envs
    device = args.device

    max_steps = round(
        task.ACTION_TIMEOUT_S * CONTROL_HZ
    )

    hold_steps = round(
        task.HOLD_S * CONTROL_HZ
    )

    scene = Scene(
        num_envs=n,
        device=device
    )

    sampler = PickResetSampler(
        seed=task.PRACTICE_SEED
    )

    arm, cube, box = sampler.sample(n)

    scene.reset_worlds(
        torch.arange(n, device=device),
        arm, cube, box
    )

    pick = load_skill(args.pick, device)
    place = load_skill(args.place, device)

    # Phase:
    # 0 = picking
    # 1 = placing
    # 2 = success
    # 3 = failure

    phase = torch.zeros(
        n, dtype=torch.long, device=device
    )

    elapsed = torch.zeros_like(phase)
    hold = torch.zeros_like(phase)
    reason = torch.zeros_like(phase)

    picked = torch.zeros(
        n, dtype=torch.bool, device=device
    )

    last_action = torch.zeros(
        (n, ACT_DIM), device=device
    )

    print("\n=== COMBINED EVALUATION ===")
    print("Worlds:", n)
    print("Seed:", task.PRACTICE_SEED)
    print("Device:", device)
    print("Steps per skill:", max_steps)
    print("Required hold steps:", hold_steps)

    with torch.no_grad():

        for step in range(2 * max_steps):

            picking = phase == 0
            placing = phase == 1
            active = picking | placing

            if not active.any():
                break

            obs = observations(
                scene, last_action
            )

            actions = torch.zeros_like(
                last_action
            )

            if picking.any():
                actions[picking] = pick(
                    obs[picking]
                )

            if placing.any():
                actions[placing] = place(
                    obs[placing]
                )

            bad_action = (
                ~torch.isfinite(actions).all(dim=1)
            )

            actions = torch.nan_to_num(
                actions,
                nan=0.0,
                posinf=0.0,
                neginf=0.0
            )

            targets, clipped = action_targets(
                scene, actions
            )

            # Completed worlds are not scored again.
            targets[~active] = scene.targets[~active]

            scene.step(targets)

            last_action[active] = clipped[active]
            elapsed[active] += 1

            poses = scene.body_poses()

            cube_pos = poses[
                :, scene.body_indices["cube"], :3
            ]

            body_vel = wp.to_torch(
                scene.state.body_qd
            ).reshape(n, -1)

            joint_vel = wp.to_torch(
                scene.state.joint_qd
            ).reshape(n, -1)

            finite = (
                torch.isfinite(poses).all(dim=(1, 2))
                & torch.isfinite(body_vel).all(dim=1)
                & torch.isfinite(joint_vel).all(dim=1)
                & torch.isfinite(
                    scene.robot_positions()
                ).all(dim=1)
            )

            lost = (
                torch.linalg.vector_norm(
                    cube_pos, dim=1
                ) > 1.0
            )

            invalid = ~finite | bad_action
            failed = active & (invalid | lost)

            # Failure reason:
            # 1 = pick timeout
            # 2 = cube lost during pick
            # 3 = invalid pick state
            # 4 = place timeout
            # 5 = cube lost during place
            # 6 = invalid place state

            reason[picking & failed & lost] = 2
            reason[picking & failed & invalid] = 3

            reason[placing & failed & lost] = 5
            reason[placing & failed & invalid] = 6

            phase[failed] = 3

            pick_state = pick_predicates(scene)
            place_state = place_predicates(scene)

            valid = active & ~failed

            condition = (
                (picking & pick_state["holding"])
                | (placing & place_state["placed"])
            )

            hold = torch.where(
                valid & condition,
                hold + 1,
                torch.zeros_like(hold)
            )

            pick_done = (
                picking
                & valid
                & (hold >= hold_steps)
            )

            place_done = (
                placing
                & valid
                & (hold >= hold_steps)
            )

            # Complete successful placements.
            phase[place_done] = 2

            # Immediate handover from pick to place.
            # Do not reset positions or velocities.
            picked[pick_done] = True
            phase[pick_done] = 1

            scene.targets[pick_done, :6] = (
                scene.robot_positions()[pick_done, :6]
            )

            last_action[pick_done] = 0
            elapsed[pick_done] = 0
            hold[pick_done] = 0

            # Timeouts after checking success.
            pick_timeout = (
                (phase == 0)
                & (elapsed >= max_steps)
            )

            place_timeout = (
                (phase == 1)
                & (elapsed >= max_steps)
            )

            reason[pick_timeout] = 1
            reason[place_timeout] = 4

            phase[pick_timeout | place_timeout] = 3

            if (step + 1) % 50 == 0:

                print(
                    f"Step {step + 1}/"
                    f"{2 * max_steps} | "
                    f"Picked: {picked.sum().item()} | "
                    f"Placed: {(phase == 2).sum().item()} | "
                    f"Failed: {(phase == 3).sum().item()}",
                    flush=True
                )

    pick_count = int(picked.sum().item())

    success_count = int(
        (phase == 2).sum().item()
    )

    labels = {
        1: "pick_timeout",
        2: "cube_lost_in_pick",
        3: "invalid_pick_state",
        4: "place_timeout",
        5: "cube_lost_in_place",
        6: "invalid_place_state",
    }

    failures = {
        name: int((reason == code).sum().item())
        for code, name in labels.items()
    }

    unfinished = int(
        ((phase == 0) | (phase == 1)).sum().item()
    )

    results = {
        "evaluation": "local_practice",
        "seed": task.PRACTICE_SEED,
        "episodes": n,
        "pick_policy": Path(args.pick).name,
        "place_policy": Path(args.place).name,
        "successful_picks": pick_count,
        "successful_placements": success_count,
        "pick_success_rate": pick_count / n,
        "conditional_place_success_rate": (
            success_count / pick_count
            if pick_count else None
        ),
        "combined_success_rate": success_count / n,
        "failures": failures,
        "unfinished": unfinished,
    }

    assert (
        success_count
        + sum(failures.values())
        + unfinished
        == n
    )

    output = Path(args.output)
    output.parent.mkdir(
        parents=True, exist_ok=True
    )

    output.write_text(
        json.dumps(results, indent=2) + "\n"
    )

    print("\n=== FINAL RESULTS ===")
    print(json.dumps(results, indent=2))
    print("\nSaved:", output)


if __name__ == "__main__":
    main()
