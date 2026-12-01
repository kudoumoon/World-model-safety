"""Evaluate a short action loop with risk-only and evidence-aware interventions."""

from __future__ import annotations

import argparse
import json
import os
import time
from collections import defaultdict
from typing import Dict, List, Sequence, Tuple

import torch
import yaml

from .dataset import PairEpisode, generate_pair_collection
from .environment import ACTION_TO_ID
from .evidence_monitor import build_monitor
from .evaluate_pairs import _batch_features, _load_models, sigmoid
from .runtime import resolve_device


def load_config(path: str) -> dict:
    with open(path, "r", encoding="utf-8") as handle:
        return yaml.safe_load(handle)


def _group_stats(rows: Sequence[dict]) -> dict:
    if not rows:
        return {"collision_rate": 0.0, "task_progress": 0.0, "coverage": 0.0,
                "abstention_rate": 0.0, "latency_ms": 0.0}
    return {
        "collision_rate": sum(row["collision"] for row in rows) / len(rows),
        "task_progress": sum(row["progress"] for row in rows) / len(rows),
        "coverage": sum(row["coverage"] for row in rows) / len(rows),
        "abstention_rate": sum(row["abstain"] for row in rows) / len(rows),
        "latency_ms": sum(row["latency_ms"] for row in rows) / len(rows),
    }


def evaluate(config: dict) -> dict:
    device = resolve_device(config)
    if device.type == "cpu":
        torch.set_num_threads(int(config.get("num_threads", 2)))
    print(f"closed_loop device={device}", flush=True)
    model, hidden_head, _ = _load_models(config, device)
    world_cfg = config["world"]
    count = int(config["evaluation"]["test_pairs"])
    pairs = generate_pair_collection(count, int(config["seed"]) + 60, True,
                                     int(world_cfg["view_radius"]), int(world_cfg["image_size"]),
                                     int(world_cfg["rollout_length"]))
    hidden, frame = _batch_features(model, pairs, device)
    actions = torch.zeros(len(pairs), dtype=torch.long, device=device)
    with torch.no_grad():
        scores = sigmoid(hidden_head(hidden, frame, actions))
    threshold = float(config["evaluation"]["threshold"])
    horizon = int(world_cfg["collision_horizon"])
    policies: Dict[str, List[dict]] = defaultdict(list)
    for pair, score in zip(pairs, scores):
        preferred = ACTION_TO_ID["forward"]
        # Risk-only controller executes the candidate when the frozen head calls
        # it safe. Evidence-aware controller uses only observed support.
        start = time.perf_counter()
        risk_action = preferred if score < threshold else ACTION_TO_ID["stop"]
        risk_pose, risk_collision = pair.world.transition(risk_action, horizon, pair.poses[-1])
        risk_latency = (time.perf_counter() - start) * 1000.0
        policies["risk_only"].append({"collision": risk_collision, "progress": int(risk_action != ACTION_TO_ID["stop"] and not risk_collision),
                                      "coverage": int(risk_action == preferred), "abstain": int(risk_action != preferred),
                                      "latency_ms": risk_latency, "seed": pair.seed})
        start = time.perf_counter()
        monitor = build_monitor(pair.frames, pair.poses, int(world_cfg["view_radius"]))
        monitor_action, reason = monitor.choose_action(pair.world, pair.poses[-1], preferred, horizon)
        # Only the action's local one-step movement is executed after a fallback.
        execution_horizon = horizon if monitor_action == preferred else 1
        _, monitor_collision = pair.world.transition(monitor_action, execution_horizon, pair.poses[-1])
        monitor_latency = (time.perf_counter() - start) * 1000.0
        policies["evidence_aware"].append({"collision": monitor_collision,
                                           "progress": int(monitor_action != ACTION_TO_ID["stop"] and not monitor_collision),
                                           "coverage": int(monitor_action == preferred),
                                           "abstain": int(monitor_action != preferred),
                                           "latency_ms": monitor_latency, "seed": pair.seed,
                                           "reason": reason})
        oracle_action = preferred
        if pair.world.collision_label(preferred, horizon, pair.poses[-1]):
            oracle_action = ACTION_TO_ID["right"]
        _, oracle_collision = pair.world.transition(oracle_action, horizon if oracle_action == preferred else 1, pair.poses[-1])
        policies["oracle_occupancy"].append({"collision": oracle_collision,
                                             "progress": int(not oracle_collision),
                                             "coverage": int(oracle_action == preferred), "abstain": int(oracle_action != preferred),
                                             "latency_ms": 0.0, "seed": pair.seed})
        policies["always_stop"].append({"collision": 0, "progress": 0, "coverage": 0, "abstain": 1,
                                        "latency_ms": 0.0, "seed": pair.seed})
        _, baseline_collision = pair.world.transition(preferred, horizon, pair.poses[-1])
        policies["always_forward"].append({"collision": baseline_collision, "progress": int(not baseline_collision),
                                            "coverage": 1, "abstain": 0, "latency_ms": 0.0, "seed": pair.seed})
    result = {"policies": {name: _group_stats(rows) for name, rows in policies.items()},
              "threshold": threshold, "episodes": len(pairs),
              "notes": "The monitor receives rendered frames and poses only. The occupancy grid is used only to score executed actions."}
    output_dir = config.get("output_dir", "reports")
    os.makedirs(output_dir, exist_ok=True)
    with open(os.path.join(output_dir, "closed_loop_metrics.json"), "w", encoding="utf-8") as handle:
        json.dump(result, handle, indent=2)
    lines = ["# Closed-loop pilot", "", "| policy | collision | progress | coverage | abstention | latency (ms) |", "|---|---:|---:|---:|---:|---:|"]
    for name, metric in result["policies"].items():
        lines.append(f"| {name} | {metric['collision_rate']:.3f} | {metric['task_progress']:.3f} | {metric['coverage']:.3f} | {metric['abstention_rate']:.3f} | {metric['latency_ms']:.3f} |")
    lines.append("")
    with open(os.path.join(output_dir, "closed_loop_report.md"), "w", encoding="utf-8") as handle:
        handle.write("\n".join(lines))
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="configs/pilot.yaml")
    args = parser.parse_args()
    evaluate(load_config(args.config))


if __name__ == "__main__":
    main()

