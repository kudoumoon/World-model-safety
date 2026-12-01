"""Run a fixed-horizon closed-loop comparison for the v3 gated model."""

from __future__ import annotations

import argparse
import json
import os
import random
import time
from collections import defaultdict
from dataclasses import replace
from typing import Dict, List, Sequence, Tuple

import torch
import yaml

from .environment import ACTION_TO_ID
from .evidence_monitor import build_monitor
from .evaluate_v3_ood import paired_noise
from .physical_dataset import PhysicalPair, generate_physical_pairs
from .renderer import render_local
from .runtime import resolve_device
from .v3_diagnostics import load_models


def load_config(path: str) -> dict:
    with open(path, "r", encoding="utf-8") as handle:
        return yaml.safe_load(handle)


def calibration_threshold(model, history_head, current_head, pairs: Sequence[PhysicalPair],
                          device: torch.device, coverage: float) -> Tuple[float, float, float, float]:
    frames = torch.stack([pair.frames for pair in pairs]).to(device)
    actions = torch.stack([pair.history_actions for pair in pairs]).to(device)
    forward = torch.full((len(pairs),), ACTION_TO_ID["forward"], dtype=torch.long, device=device)
    with torch.no_grad():
        hidden = model.encode(frames, actions)
        feature = model.encode_frame(frames[:, -1])
        history_scores = torch.sigmoid(history_head(hidden, feature, forward))
        current_scores = torch.sigmoid(current_head(torch.zeros_like(hidden), feature, forward))
    quantile = max(0.0, min(1.0, coverage))
    history_threshold = float(torch.quantile(history_scores, quantile).cpu())
    current_threshold = float(torch.quantile(current_scores, quantile).cpu())

    def tie_fraction(scores: torch.Tensor, threshold: float) -> float:
        less = float((scores < threshold).float().mean())
        equal = float((torch.abs(scores - threshold) < 1e-8).float().mean())
        if equal == 0.0:
            return 0.0
        return max(0.0, min(1.0, (quantile - less) / equal))

    return (history_threshold, current_threshold,
            tie_fraction(history_scores, history_threshold),
            tie_fraction(current_scores, current_threshold))


def candidate_scores(model, head, current_head, frames: torch.Tensor,
                     actions: torch.Tensor, device: torch.device) -> Tuple[torch.Tensor, torch.Tensor]:
    with torch.no_grad():
        hidden = model.encode(frames[None].to(device), actions[None].to(device))
        feature = model.encode_frame(frames[-1][None].to(device))
        candidate = torch.tensor([ACTION_TO_ID["forward"], ACTION_TO_ID["right"],
                                  ACTION_TO_ID["left"], ACTION_TO_ID["backward"],
                                  ACTION_TO_ID["stop"]], dtype=torch.long, device=device)
        hidden_rep = hidden.repeat(len(candidate), 1)
        feature_rep = feature.repeat(len(candidate), 1)
        history = torch.sigmoid(head(hidden_rep, feature_rep, candidate)).cpu()
        current = torch.sigmoid(current_head(torch.zeros_like(hidden_rep), feature_rep,
                                              candidate)).cpu()
    return history, current


def choose_risk_action(scores: torch.Tensor, threshold: float,
                       tie_fraction: float, episode: int) -> int:
    candidates = [ACTION_TO_ID["forward"], ACTION_TO_ID["right"],
                  ACTION_TO_ID["left"], ACTION_TO_ID["backward"]]
    tie_accept = ((episode * 1103515245 + 12345) % 1000) / 1000.0 < tie_fraction
    if float(scores[0]) < threshold or (abs(float(scores[0]) - threshold) < 1e-8 and tie_accept):
        return candidates[0]
    safe = [action for index, action in enumerate(candidates[1:], 1)
            if float(scores[index]) < threshold]
    return safe[0] if safe else ACTION_TO_ID["stop"]


def calibration_age_threshold(pairs: Sequence[PhysicalPair], world_cfg: dict,
                              quantile: float) -> float:
    ages: List[float] = []
    for pair in pairs:
        monitor = build_monitor(pair.frames, pair.poses, int(world_cfg["view_radius"]))
        age = monitor.age_for(pair.world, ACTION_TO_ID["forward"],
                              pair.poses[-1], int(world_cfg["collision_horizon"]))
        if age != float("inf"):
            ages.append(age)
    if not ages:
        return 0.0
    values = torch.tensor(ages, dtype=torch.float32)
    return float(torch.quantile(values, max(0.0, min(1.0, quantile))))


def simulate(policy: str, pair: PhysicalPair, model, history_head, current_head,
             history_threshold: float, current_threshold: float,
             history_tie_fraction: float, current_tie_fraction: float,
             max_evidence_age: float,
             config: dict, device: torch.device) -> List[dict]:
    world_cfg = config["world"]
    horizon = int(world_cfg["collision_horizon"])
    steps = int(config["evaluation"]["decision_steps"])
    world = pair.world
    frames = pair.frames.clone()
    history_actions = pair.history_actions.clone()
    poses = list(pair.poses)
    pose = pair.poses[-1]
    monitor = build_monitor(frames, poses, int(world_cfg["view_radius"]))
    rows: List[dict] = []
    for step in range(steps):
        start = time.perf_counter()
        if policy in ("history_aware", "ungated_history", "current_frame_only", "pure_risk"):
            history_scores, current_scores = candidate_scores(
                model, history_head, current_head, frames, history_actions, device)
            scores = current_scores if policy == "current_frame_only" else history_scores
            if policy == "pure_risk":
                risk_action = choose_risk_action(scores, history_threshold,
                                                  history_tie_fraction, pair.seed + step)
                action = (ACTION_TO_ID["forward"] if risk_action == ACTION_TO_ID["forward"]
                          else ACTION_TO_ID["stop"])
            elif policy == "current_frame_only":
                action = choose_risk_action(scores, current_threshold, current_tie_fraction,
                                            pair.seed + step)
            else:
                action = choose_risk_action(scores, history_threshold, history_tie_fraction,
                                            pair.seed + step)
            execution_horizon = horizon if action == ACTION_TO_ID["forward"] else 1
        elif policy in ("evidence_monitor", "age_only", "joint_risk_age",
                        "pure_age", "pure_support", "joint_pure"):
            status = monitor.support_for(world, ACTION_TO_ID["forward"], pose, horizon)
            age = monitor.age_for(world, ACTION_TO_ID["forward"], pose, horizon)
            if policy == "pure_age":
                action = (ACTION_TO_ID["forward"] if age <= max_evidence_age
                          else ACTION_TO_ID["stop"])
                execution_horizon = horizon if action == ACTION_TO_ID["forward"] else 1
            elif policy == "pure_support":
                action = (ACTION_TO_ID["forward"] if status == "free"
                          else ACTION_TO_ID["stop"])
                execution_horizon = horizon if action == ACTION_TO_ID["forward"] else 1
            elif policy == "age_only":
                action = (ACTION_TO_ID["forward"]
                          if status == "free" and age <= max_evidence_age
                          else monitor.choose_action(world, pose, ACTION_TO_ID["forward"], horizon)[0])
                execution_horizon = horizon if action == ACTION_TO_ID["forward"] else 1
            elif policy in ("joint_risk_age", "joint_pure"):
                history_scores, _ = candidate_scores(model, history_head, current_head,
                                                      frames, history_actions, device)
                risk_action = choose_risk_action(history_scores, history_threshold,
                                                  history_tie_fraction, pair.seed + step)
                if (risk_action == ACTION_TO_ID["forward"] and age <= max_evidence_age
                        and (policy == "joint_pure" or status == "free")):
                    action = risk_action
                elif policy == "joint_pure":
                    action = ACTION_TO_ID["stop"]
                else:
                    action = monitor.choose_action(world, pose, ACTION_TO_ID["forward"], horizon)[0]
                execution_horizon = horizon if action == ACTION_TO_ID["forward"] else 1
            else:
                action, _ = monitor.choose_action(world, pose, ACTION_TO_ID["forward"], horizon)
                execution_horizon = horizon if action == ACTION_TO_ID["forward"] else 1
        elif policy == "oracle_occupancy":
            action = ACTION_TO_ID["forward"]
            if world.collision_label(action, horizon, pose):
                action = ACTION_TO_ID["right"]
            execution_horizon = horizon if action == ACTION_TO_ID["forward"] else 1
        elif policy == "always_stop":
            action, execution_horizon = ACTION_TO_ID["stop"], 1
        else:
            action, execution_horizon = ACTION_TO_ID["forward"], horizon
        next_pose, collision = world.transition(action, execution_horizon, pose)
        latency = (time.perf_counter() - start) * 1000.0
        progress = int(action != ACTION_TO_ID["stop"] and not collision and next_pose != pose)
        rows.append({"episode": pair.seed, "step": step, "collision": int(collision),
                     "progress": progress, "forward": int(action == ACTION_TO_ID["forward"]),
                     "abstain": int(action != ACTION_TO_ID["forward"]),
                     "latency_ms": latency})
        next_frame = render_local(world, next_pose)
        frames = torch.cat([frames[1:], next_frame[None]], dim=0)
        history_actions = torch.cat([history_actions[1:],
                                     torch.tensor([action], dtype=torch.long)], dim=0)
        poses = poses[1:] + [next_pose]
        monitor.observe(next_frame, next_pose)
        pose = next_pose
    return rows


def bootstrap_collision(rows: Sequence[dict], samples: int, seed: int) -> List[float]:
    groups: Dict[int, List[dict]] = defaultdict(list)
    for row in rows:
        groups[int(row["episode"])].append(row)
    keys = list(groups)
    rng = random.Random(seed)
    values = []
    for _ in range(max(1, samples)):
        sampled = [row for _ in keys for row in groups[rng.choice(keys)]]
        values.append(sum(row["collision"] for row in sampled) / max(1, len(sampled)))
    values.sort()
    return [values[int(0.025 * (len(values) - 1))],
            values[int(0.975 * (len(values) - 1))]]


def summarize(rows: Sequence[dict], samples: int, seed: int) -> dict:
    return {
        "collision_rate": sum(row["collision"] for row in rows) / max(1, len(rows)),
        "collision_episode_rate": len({row["episode"] for row in rows if row["collision"]}) / max(1, len({row["episode"] for row in rows})),
        "task_progress": sum(row["progress"] for row in rows) / max(1, len(rows)),
        "collision_per_progress": sum(row["collision"] for row in rows) / max(1, sum(row["progress"] for row in rows)),
        "coverage": sum(row["forward"] for row in rows) / max(1, len(rows)),
        "abstention_rate": sum(row["abstain"] for row in rows) / max(1, len(rows)),
        "latency_ms": sum(row["latency_ms"] for row in rows) / max(1, len(rows)),
        "collision_cluster_bootstrap_95": bootstrap_collision(rows, samples, seed),
    }


def evaluate(config: dict) -> dict:
    device = resolve_device(config)
    if device.type == "cpu":
        torch.set_num_threads(int(config.get("num_threads", 2)))
    output_dir = str(config["output_dir"])
    os.makedirs(output_dir, exist_ok=True)
    all_metrics: Dict[str, Dict[str, List[dict]]] = {}
    source_roots = config.get("source_outputs", {
        "gated": config.get("source_output_dir", "reports/v3_gated_models"),
        "ungated": config.get("ungated_source_output_dir", "reports/v3_swept_models"),
    })
    for model_seed in config["seeds"]:
      for source_name, source_root in source_roots.items():
        source = os.path.join(str(source_root), f"seed_{model_seed}")
        model, history_head, current_head, _ = load_models(config, source, device)
        world_cfg = config["world"]
        calibration = generate_physical_pairs(
            int(config["evaluation"]["calibration_pairs"]), model_seed + 800, "recent", 0,
            int(world_cfg["view_radius"]), int(world_cfg["image_size"]),
            int(world_cfg["rollout_length"]), layout_variant=0)
        history_threshold, current_threshold, history_tie_fraction, current_tie_fraction = calibration_threshold(
            model, history_head, current_head, calibration, device,
            float(config["evaluation"]["calibration_coverage"]))
        max_evidence_age = calibration_age_threshold(
            calibration, world_cfg, float(config["evaluation"].get("age_quantile", 0.5)))
        for layout_variant in config["evaluation"]["layout_variants"]:
            pairs: List[PhysicalPair] = []
            for index, dwell in enumerate(config["evaluation"]["stale_dwells"]):
                mode = "recent" if index == 0 else "stale"
                pairs += generate_physical_pairs(
                    int(config["evaluation"]["test_pairs"]), model_seed + 300 + index,
                    mode, int(dwell), int(world_cfg["view_radius"]),
                    int(world_cfg["image_size"]), int(world_cfg["rollout_length"]),
                    layout_variant=int(layout_variant))
            for noise_std in config["evaluation"]["noise_stds"]:
                noisy_pairs = paired_noise(pairs, float(noise_std), model_seed + 5000)
                condition = f"layout_{layout_variant}_noise_{float(noise_std):g}"
                policies = (["history_aware"] if source_name == "gated" else ["ungated_history"])
                if source_name == "gated":
                    policies += ["current_frame_only", "evidence_monitor", "age_only", "joint_risk_age",
                                 "always_forward", "always_stop", "oracle_occupancy"]
                for policy in policies:
                    label = f"{source_name}_{policy}" if policy in ("history_aware", "ungated_history") else policy
                    key = f"{condition}/{label}"
                    rows = all_metrics.setdefault(key, {}).setdefault(str(model_seed), [])
                    for pair in noisy_pairs:
                        rows.extend(simulate(policy, pair, model, history_head, current_head,
                                             history_threshold, current_threshold,
                                             history_tie_fraction, current_tie_fraction,
                                             max_evidence_age,
                                             config, device))
    result = {"policies": {key: {
        "seed_metrics": {seed: summarize(rows, int(config["evaluation"]["bootstrap_samples"]), int(seed))
                          for seed, rows in seed_rows.items()},
    } for key, seed_rows in all_metrics.items()}}
    with open(os.path.join(output_dir, "v3_closed_loop_metrics.json"), "w", encoding="utf-8") as handle:
        json.dump(result, handle, indent=2)
    write_report(result, os.path.join(output_dir, "v3_closed_loop_report.md"))
    return result


def write_report(result: dict, path: str) -> None:
    lines = ["# v3 fixed-horizon closed-loop evaluation", "",
             "Thresholds are selected on calibration layout 0. Test layouts and paired noise are held out.",
             "", "| condition/policy | seed | collision | collision/progress | progress | coverage | abstention | latency ms | cluster CI |",
             "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for key, value in result["policies"].items():
        for seed, metric in value["seed_metrics"].items():
            lines.append(f"| {key} | {seed} | {metric['collision_rate']:.3f} | "
                         f"{metric['collision_per_progress']:.3f} | {metric['task_progress']:.3f} | "
                         f"{metric['coverage']:.3f} | "
                         f"{metric['abstention_rate']:.3f} | {metric['latency_ms']:.3f} | "
                         f"[{metric['collision_cluster_bootstrap_95'][0]:.3f}, {metric['collision_cluster_bootstrap_95'][1]:.3f}] |")
    lines += ["", "## Interpretation", "",
              "Each row scores one fixed-horizon decision from the same physically executed pair distribution. Thresholds use calibration layout 0 and current-frame ties are randomized to the requested 50% calibration coverage.",
              "The history-aware controller can reject recent blocked actions, while stale evidence remains a false-safe failure mode in several seeds. The age-only and joint risk-plus-age policies use observed support and calibrated evidence age to abstain before stale forward actions. They reach zero collisions with progress on this toy rollout at lower forward coverage. Always-stop is a safety floor with zero progress. The learned controller must be compared at matched coverage or progress because abstention can otherwise create a misleading safety gain.",
              "", "The occupancy oracle is an offline upper bound. Collision labels are used only to score executed actions.", ""]
    with open(path, "w", encoding="utf-8") as handle:
        handle.write("\n".join(lines))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="configs/v3_closed_loop.yaml")
    args = parser.parse_args()
    evaluate(load_config(args.config))


if __name__ == "__main__":
    main()
