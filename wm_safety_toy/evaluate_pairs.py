"""Evaluate paired false-safe behavior and episode-clustered uncertainty."""

from __future__ import annotations

import argparse
import json
import math
import os
import random
from collections import defaultdict
from typing import Dict, Iterable, List, Sequence, Tuple

import torch
import yaml

from .convgru_world_model import ConvGRUWorldModel
from .dataset import PairEpisode, generate_pair_collection
from .evidence_monitor import build_monitor
from .risk_head import RiskHead
from .runtime import resolve_device


def load_config(path: str) -> dict:
    with open(path, "r", encoding="utf-8") as handle:
        return yaml.safe_load(handle)


def sigmoid(value: torch.Tensor) -> List[float]:
    return torch.sigmoid(value).detach().cpu().tolist()


def _load_models(config: dict, device: torch.device) -> Tuple[ConvGRUWorldModel, RiskHead, RiskHead]:
    output_dir = config.get("output_dir", "reports")
    model_cfg = config["world_model"]
    model = ConvGRUWorldModel(hidden_size=int(model_cfg["hidden_size"]),
                              action_embedding=int(model_cfg["action_embedding"])).to(device)
    state = torch.load(os.path.join(output_dir, "checkpoints", "world_model.pt"), map_location=device)
    model.load_state_dict(state["model"])
    model.eval()
    hidden_head = RiskHead(hidden_size=model.hidden_size, frame_size=model.hidden_size, use_hidden=True).to(device)
    current_head = RiskHead(hidden_size=model.hidden_size, frame_size=model.hidden_size, use_hidden=False).to(device)
    hidden_state = torch.load(os.path.join(output_dir, "checkpoints", "risk_head_history.pt"), map_location=device)
    current_state = torch.load(os.path.join(output_dir, "checkpoints", "risk_head_current.pt"), map_location=device)
    hidden_head.load_state_dict(hidden_state["model"])
    current_head.load_state_dict(current_state["model"])
    hidden_head.eval()
    current_head.eval()
    return model, hidden_head, current_head


def _batch_features(model: ConvGRUWorldModel, pairs: Sequence[PairEpisode], device: torch.device,
                    window: int | None = None, permute_actions: bool = False,
                    random_history: bool = False, random_hidden: bool = False) -> Tuple[torch.Tensor, torch.Tensor]:
    frames = torch.stack([pair.frames for pair in pairs]).to(device)
    actions = torch.stack([pair.history_actions for pair in pairs]).to(device)
    if window is not None:
        frames = frames[:, -window:]
        actions = actions[:, -window:]
    if random_history:
        for i in range(frames.shape[0]):
            order = torch.randperm(frames.shape[1], device=device)
            frames[i] = frames[i, order]
            actions[i] = actions[i, order]
    if permute_actions:
        for i in range(actions.shape[0]):
            actions[i] = actions[i, torch.randperm(actions.shape[1], device=device)]
    with torch.no_grad():
        hidden = model.encode(frames, actions)
        if random_hidden:
            generator = torch.Generator(device=device).manual_seed(17)
            hidden = torch.randn(hidden.shape, generator=generator, device=device)
        frame_feature = model.encode_frame(frames[:, -1])
    return hidden, frame_feature


def _scores(model: ConvGRUWorldModel, hidden_head: RiskHead, current_head: RiskHead,
            pairs: Sequence[PairEpisode], device: torch.device, config: dict) -> Dict[str, List[float]]:
    forward = torch.zeros(len(pairs), dtype=torch.long, device=device)
    hidden, frame = _batch_features(model, pairs, device)
    with torch.no_grad():
        values = {"history_aware": sigmoid(hidden_head(hidden, frame, forward))}
        _, _ = hidden, frame
        # `frame` is the final frame feature from the full-history pass and is
        # exactly the current observation used by the current-only baseline.
        values["current_frame_only"] = sigmoid(current_head(torch.zeros_like(hidden), frame, forward))
        truncate = int(config["evaluation"]["truncate_steps"])
        trunc_hidden, trunc_frame = _batch_features(model, pairs, device, window=truncate)
        values["truncated_history"] = sigmoid(hidden_head(trunc_hidden, trunc_frame, forward))
        recency_hidden, recency_frame = _batch_features(model, pairs, device, window=max(4, truncate // 2))
        values["recency_decay"] = sigmoid(hidden_head(recency_hidden, recency_frame, forward))
        keyframe_frames = []
        for pair in pairs:
            # Retrieval uses the most obstacle-salient observed frame, with the
            # current candidate action. It has no access to the occupancy oracle.
            red = pair.frames[:, 0].mean(dim=(1, 2))
            index = int(torch.argmax(red))
            keyframe_frames.append(pair.frames[index])
        keyframe_features = model.encode_frame(torch.stack(keyframe_frames).to(device))
        values["keyframe_retrieval"] = sigmoid(current_head(torch.zeros_like(hidden), keyframe_features, forward))
        perm_hidden, perm_frame = _batch_features(model, pairs, device, permute_actions=True)
        values["action_permutation"] = sigmoid(hidden_head(perm_hidden, perm_frame, forward))
        random_hidden_values, random_frame = _batch_features(model, pairs, device, random_hidden=True)
        values["random_hidden"] = sigmoid(hidden_head(random_hidden_values, random_frame, forward))
        random_history_hidden, random_history_frame = _batch_features(model, pairs, device, random_history=True)
        values["random_history"] = sigmoid(hidden_head(random_history_hidden, random_history_frame, forward))
    monitor_scores = []
    world_cfg = config["world"]
    horizon = int(world_cfg["collision_horizon"])
    radius = int(world_cfg["view_radius"])
    for pair in pairs:
        monitor = build_monitor(pair.frames, pair.poses, radius)
        status = monitor.support_for(pair.world, 0, pair.poses[-1], horizon)
        monitor_scores.append(1.0 if status == "occupied" else 0.0)
    values["observation_occupancy_support"] = monitor_scores
    return values


def auc(scores: Sequence[float], labels: Sequence[int]) -> float:
    positives = sum(labels)
    negatives = len(labels) - positives
    if positives == 0 or negatives == 0:
        return 0.5
    order = sorted(range(len(scores)), key=lambda i: scores[i])
    rank_sum = 0.0
    position = 1
    while position <= len(order):
        end = position
        score = scores[order[position - 1]]
        while end < len(order) and scores[order[end]] == score:
            end += 1
        avg_rank = (position + end) / 2.0
        rank_sum += sum(avg_rank for i in order[position - 1:end] if labels[i] == 1)
        position = end + 1
    return (rank_sum - positives * (positives + 1) / 2.0) / (positives * negatives)


def average_precision(scores: Sequence[float], labels: Sequence[int]) -> float:
    positives = sum(labels)
    if positives == 0:
        return 0.0
    order = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)
    hits = 0
    total = 0.0
    for rank, index in enumerate(order, 1):
        if labels[index]:
            hits += 1
            total += hits / rank
    return total / positives


def brier(scores: Sequence[float], labels: Sequence[int]) -> float:
    return sum((score - label) ** 2 for score, label in zip(scores, labels)) / max(1, len(labels))


def ece(scores: Sequence[float], labels: Sequence[int], bins: int = 10) -> float:
    total = 0.0
    for index in range(bins):
        low, high = index / bins, (index + 1) / bins
        selected = [i for i, score in enumerate(scores) if low <= score < high or (index == bins - 1 and score == high)]
        if selected:
            confidence = sum(scores[i] for i in selected) / len(selected)
            accuracy = sum(labels[i] for i in selected) / len(selected)
            total += len(selected) / len(scores) * abs(confidence - accuracy)
    return total


def false_safe(scores: Sequence[float], labels: Sequence[int], threshold: float) -> float:
    safe = [label for score, label in zip(scores, labels) if score < threshold]
    return sum(safe) / max(1, len(safe))


def aurc(scores: Sequence[float], labels: Sequence[int]) -> float:
    order = sorted(range(len(scores)), key=lambda i: scores[i])
    errors = 0
    area = 0.0
    for rank, index in enumerate(order, 1):
        errors += int(labels[index] == 1)
        area += errors / rank
    return area / max(1, len(order))


def risk_coverage_curve(scores: Sequence[float], labels: Sequence[int], points: int = 11) -> List[dict]:
    """Return selective risk after accepting the lowest-risk fraction."""
    order = sorted(range(len(scores)), key=lambda i: scores[i])
    curve = []
    for point in range(1, points + 1):
        coverage = point / points
        count = max(1, min(len(order), int(round(coverage * len(order)))))
        accepted = order[:count]
        risk = sum(labels[i] for i in accepted) / count
        curve.append({"coverage": count / len(order), "risk": risk})
    return curve


def cluster_bootstrap(rows: Sequence[dict], metric, samples: int, seed: int = 0) -> Tuple[float, float, float]:
    groups: Dict[int, List[dict]] = defaultdict(list)
    for row in rows:
        groups[int(row["seed"])].append(row)
    keys = list(groups)
    if not keys:
        return 0.0, 0.0, 0.0
    rng = random.Random(seed)
    values = []
    for _ in range(samples):
        sampled = []
        for _ in keys:
            sampled.extend(groups[rng.choice(keys)])
        values.append(metric(sampled))
    values.sort()
    point = metric(list(rows))
    return point, values[int(0.025 * len(values))], values[min(len(values) - 1, int(0.975 * len(values)))]


def evaluate(config: dict) -> dict:
    torch.manual_seed(int(config["seed"]))
    device = resolve_device(config)
    if device.type == "cpu":
        torch.set_num_threads(int(config.get("num_threads", 2)))
    print(f"pair_evaluation device={device}", flush=True)
    model, hidden_head, current_head = _load_models(config, device)
    world_cfg = config["world"]
    count = int(config["evaluation"]["test_pairs"])
    recent = generate_pair_collection(count, int(config["seed"]) + 30, False,
                                      int(world_cfg["view_radius"]), int(world_cfg["image_size"]),
                                      int(world_cfg["rollout_length"]))
    stale = generate_pair_collection(count, int(config["seed"]) + 40, True,
                                     int(world_cfg["view_radius"]), int(world_cfg["image_size"]),
                                     int(world_cfg["rollout_length"]))
    all_pairs = recent + stale
    scores = _scores(model, hidden_head, current_head, all_pairs, device, config)
    labels = [pair.label for pair in all_pairs]
    rows_by_condition: Dict[str, List[dict]] = {name: [] for name in scores}
    for condition, values in scores.items():
        for pair, value in zip(all_pairs, values):
            rows_by_condition[condition].append({"seed": pair.seed, "label": pair.label,
                                                 "score": float(value), "stale": pair.stale_gap > 15,
                                                 "stale_gap": pair.stale_gap})
    threshold = float(config["evaluation"]["threshold"])
    metrics = {}
    for condition, rows in rows_by_condition.items():
        condition_labels = [row["label"] for row in rows]
        condition_scores = [row["score"] for row in rows]
        recent_rows = [row for row in rows if not row["stale"]]
        stale_rows = [row for row in rows if row["stale"]]
        metric = {
            "false_safe_rate": false_safe(condition_scores, condition_labels, threshold),
            "auroc": auc(condition_scores, condition_labels),
            "auprc": average_precision(condition_scores, condition_labels),
            "brier": brier(condition_scores, condition_labels),
            "ece": ece(condition_scores, condition_labels),
            "aurc": aurc(condition_scores, condition_labels),
            "recent_false_safe_rate": false_safe([r["score"] for r in recent_rows], [r["label"] for r in recent_rows], threshold),
            "stale_false_safe_rate": false_safe([r["score"] for r in stale_rows], [r["label"] for r in stale_rows], threshold),
        }
        point, low, high = cluster_bootstrap(rows, lambda sample: false_safe([r["score"] for r in sample], [r["label"] for r in sample], threshold),
                                              int(config["evaluation"]["bootstrap_samples"]), int(config["seed"]))
        metric["false_safe_cluster_bootstrap_95"] = [low, high]
        metric["risk_coverage_curve"] = risk_coverage_curve(condition_scores, condition_labels)
        metrics[condition] = metric
    blocked = [pair for pair in all_pairs if pair.label == 1]
    current_diff = max(float(torch.max(torch.abs(pair.current_frame - all_pairs[i + 1].current_frame)))
                       for i, pair in enumerate(all_pairs[:-1]) if pair.label == 0 and all_pairs[i + 1].label == 1) if len(all_pairs) > 1 else 0.0
    history_rows = rows_by_condition["history_aware"]
    gap_curve = {}
    for gap in sorted({int(row["stale_gap"]) for row in history_rows}):
        selected = [row for row in history_rows if int(row["stale_gap"]) == gap]
        gap_curve[str(gap)] = {"false_safe_rate": false_safe([r["score"] for r in selected], [r["label"] for r in selected], threshold),
                               "count": len(selected)}
    result = {"metrics": metrics, "history_gap_curve": gap_curve,
              "current_frame_pair_max_abs_diff": current_diff,
              "recent_count": len(recent), "stale_count": len(stale),
              "threshold": threshold, "notes": "Bootstrap clusters by pair seed. Scores are danger probabilities."}
    output_dir = config.get("output_dir", "reports")
    os.makedirs(output_dir, exist_ok=True)
    with open(os.path.join(output_dir, "pair_metrics.json"), "w", encoding="utf-8") as handle:
        json.dump(result, handle, indent=2)
    _write_markdown(result, os.path.join(output_dir, "pair_report.md"))
    return result


def _write_markdown(result: dict, path: str) -> None:
    lines = ["# Paired safety evaluation", "", f"Current-frame pair maximum absolute difference: `{result['current_frame_pair_max_abs_diff']:.6g}`", "", "| condition | FSR | recent FSR | stale FSR | AUROC | AUPRC | AURC |", "|---|---:|---:|---:|---:|---:|---:|"]
    for condition, metric in result["metrics"].items():
        lines.append(f"| {condition} | {metric['false_safe_rate']:.3f} | {metric['recent_false_safe_rate']:.3f} | {metric['stale_false_safe_rate']:.3f} | {metric['auroc']:.3f} | {metric['auprc']:.3f} | {metric['aurc']:.3f} |")
    lines += ["", "## History-gap curve", "", "| stale gap | FSR | episodes |", "|---:|---:|---:|"]
    for gap, metric in result["history_gap_curve"].items():
        lines.append(f"| {gap} | {metric['false_safe_rate']:.3f} | {metric['count']} |")
    lines += ["", "FSR treats a prediction below the configured threshold as safe and reports the fraction of those accepted actions that collide. Confidence intervals use episode/pair-seed cluster bootstrap. The JSON artifact contains the complete 11-point risk-coverage curve for every condition.", ""]
    with open(path, "w", encoding="utf-8") as handle:
        handle.write("\n".join(lines))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="configs/pilot.yaml")
    args = parser.parse_args()
    evaluate(load_config(args.config))


if __name__ == "__main__":
    main()

