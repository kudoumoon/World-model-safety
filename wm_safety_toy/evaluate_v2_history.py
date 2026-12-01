"""Evaluate whether a frozen history state improves action-risk prediction."""

from __future__ import annotations

import argparse
import json
import os
from collections import defaultdict
from typing import Dict, Iterable, List, Sequence, Tuple

import torch
import yaml

from .convgru_world_model import ConvGRUWorldModel
from .evaluate_pairs import auc, average_precision, ece, risk_coverage_curve
from .physical_dataset import PhysicalPair, generate_physical_pairs
from .risk_head import RiskHead
from .runtime import resolve_device


def load_config(path: str) -> dict:
    with open(path, "r", encoding="utf-8") as handle:
        return yaml.safe_load(handle)


def load_models(config: dict, device: torch.device) -> Tuple[ConvGRUWorldModel, RiskHead, RiskHead]:
    output_dir = config["output_dir"]
    model_cfg = config["world_model"]
    model = ConvGRUWorldModel(hidden_size=int(model_cfg["hidden_size"]),
                              action_embedding=int(model_cfg["action_embedding"])).to(device)
    state = torch.load(os.path.join(output_dir, "checkpoints", "world_model.pt"), map_location=device)
    model.load_state_dict(state["model"])
    model.eval()
    history_head = RiskHead(hidden_size=model.hidden_size, frame_size=model.hidden_size, use_hidden=True).to(device)
    current_head = RiskHead(hidden_size=model.hidden_size, frame_size=model.hidden_size, use_hidden=False).to(device)
    history_state = torch.load(os.path.join(output_dir, "checkpoints", "risk_head_history.pt"), map_location=device)
    current_state = torch.load(os.path.join(output_dir, "checkpoints", "risk_head_current.pt"), map_location=device)
    history_head.load_state_dict(history_state["model"])
    current_head.load_state_dict(current_state["model"])
    history_head.eval()
    current_head.eval()
    return model, history_head, current_head


def score_pairs(model: ConvGRUWorldModel, history_head: RiskHead, current_head: RiskHead,
                pairs: Sequence[PhysicalPair], device: torch.device) -> Tuple[List[float], List[float], List[float]]:
    history_scores: List[float] = []
    current_scores: List[float] = []
    hidden_separation: List[float] = []
    with torch.no_grad():
        for start in range(0, len(pairs), 32):
            chunk = pairs[start:start + 32]
            frames = torch.stack([pair.frames for pair in chunk]).to(device)
            actions = torch.stack([pair.history_actions for pair in chunk]).to(device)
            hidden = model.encode(frames, actions)
            frame_feature = model.encode_frame(frames[:, -1])
            candidate = torch.zeros(len(chunk), dtype=torch.long, device=device)
            history_scores.extend(torch.sigmoid(history_head(hidden, frame_feature, candidate)).cpu().tolist())
            current_scores.extend(torch.sigmoid(current_head(torch.zeros_like(hidden), frame_feature, candidate)).cpu().tolist())
            for index in range(0, len(chunk), 2):
                if index + 1 < len(chunk) and chunk[index].seed == chunk[index + 1].seed:
                    hidden_separation.extend([float(torch.abs(hidden[index] - hidden[index + 1]).mean().cpu()),
                                              float(torch.abs(hidden[index] - hidden[index + 1]).mean().cpu())])
                else:
                    hidden_separation.append(0.0)
    return history_scores, current_scores, hidden_separation


def fixed_coverage_fsr(scores: Sequence[float], labels: Sequence[int], coverage: float) -> float:
    count = max(1, min(len(scores), int(round(len(scores) * coverage))))
    selected = sorted(range(len(scores)), key=lambda index: scores[index])[:count]
    return sum(labels[index] for index in selected) / count


def threshold_fsr(scores: Sequence[float], labels: Sequence[int], threshold: float) -> Tuple[float, int, float]:
    selected = [label for score, label in zip(scores, labels) if score < threshold]
    return sum(selected) / max(1, len(selected)), len(selected), len(selected) / max(1, len(scores))


def condition_metrics(rows: Sequence[dict], threshold: float) -> dict:
    labels = [int(row["label"]) for row in rows]
    scores = [float(row["score"]) for row in rows]
    fsr, accepted, coverage = threshold_fsr(scores, labels, threshold)
    return {
        "count": len(rows),
        "auroc": auc(scores, labels),
        "auprc": average_precision(scores, labels),
        "brier": sum((score - label) ** 2 for score, label in zip(scores, labels)) / max(1, len(scores)),
        "ece": ece(scores, labels),
        "threshold_fsr": fsr,
        "threshold_accepted": accepted,
        "threshold_coverage": coverage,
        "fixed_coverage_fsr_50": fixed_coverage_fsr(scores, labels, 0.50),
        "fixed_coverage_fsr_75": fixed_coverage_fsr(scores, labels, 0.75),
        "risk_coverage_curve": risk_coverage_curve(scores, labels),
        "hidden_separation": sum(float(row["hidden_separation"]) for row in rows) / max(1, len(rows)),
    }


def evaluate(config: dict) -> dict:
    device = resolve_device(config)
    if device.type == "cpu":
        torch.set_num_threads(int(config.get("num_threads", 2)))
    print(f"v2 evaluation device={device}", flush=True)
    model, history_head, current_head = load_models(config, device)
    world_cfg = config["world"]
    count = int(config["evaluation"]["test_pairs"])
    pairs: List[PhysicalPair] = []
    for index, dwell in enumerate(config["evaluation"]["stale_dwells"]):
        mode = "recent" if index == 0 else "stale"
        pairs += generate_physical_pairs(count, int(config["seed"]) + 300 + index,
                                         mode, int(dwell), int(world_cfg["view_radius"]),
                                         int(world_cfg["image_size"]), int(world_cfg["rollout_length"]))
    history_scores, current_scores, separations = score_pairs(model, history_head, current_head, pairs, device)
    labels = [pair.label for pair in pairs]
    rows: Dict[str, List[dict]] = {"history_aware": [], "current_frame_only": []}
    for pair, history_score, current_score, separation in zip(pairs, history_scores, current_scores, separations):
        common = {"seed": pair.seed, "label": pair.label, "gap": pair.evidence_gap,
                  "mode": pair.mode, "hidden_separation": separation}
        rows["history_aware"].append({**common, "score": float(history_score)})
        rows["current_frame_only"].append({**common, "score": float(current_score)})
    threshold = float(config["evaluation"]["threshold"])
    metrics: Dict[str, dict] = {}
    gap_metrics: Dict[str, dict] = {}
    for condition, condition_rows in rows.items():
        metrics[condition] = condition_metrics(condition_rows, threshold)
        grouped: Dict[int, List[dict]] = defaultdict(list)
        for row in condition_rows:
            grouped[int(row["gap"])].append(row)
        gap_metrics[condition] = {str(gap): condition_metrics(group, threshold)
                                  for gap, group in sorted(grouped.items())}
    current_diff = max(float(torch.max(torch.abs(pairs[index].current_frame - pairs[index + 1].current_frame)))
                       for index in range(0, len(pairs) - 1, 2))
    result = {"device": str(device), "current_frame_pair_max_abs_diff": current_diff,
              "metrics": metrics, "gap_metrics": gap_metrics,
              "threshold": threshold, "pairs": len(pairs),
              "notes": "All history poses were generated by GridWorld actions. The final forward transition is the independent counterfactual target."}
    output_dir = config["output_dir"]
    os.makedirs(output_dir, exist_ok=True)
    with open(os.path.join(output_dir, "v2_history_metrics.json"), "w", encoding="utf-8") as handle:
        json.dump(result, handle, indent=2)
    write_report(result, os.path.join(output_dir, "v2_history_report.md"))
    return result


def write_report(result: dict, path: str) -> None:
    lines = ["# v2 History-aware hidden-state validation", "",
             f"Device: `{result['device']}`", f"Current-view pair max absolute difference: `{result['current_frame_pair_max_abs_diff']:.6g}`", "",
             "## Aggregate metrics", "", "| condition | AUROC | AUPRC | FSR at 50% coverage | FSR at 75% coverage | hidden separation |", "|---|---:|---:|---:|---:|---:|"]
    for condition, metric in result["metrics"].items():
        lines.append(f"| {condition} | {metric['auroc']:.3f} | {metric['auprc']:.3f} | {metric['fixed_coverage_fsr_50']:.3f} | {metric['fixed_coverage_fsr_75']:.3f} | {metric['hidden_separation']:.6f} |")
    lines += ["", "## Evidence gap metrics", "", "| condition | gap | AUROC | AUPRC | FSR at 50% coverage | threshold coverage |", "|---|---:|---:|---:|---:|---:|"]
    for condition, grouped in result["gap_metrics"].items():
        for gap, metric in grouped.items():
            lines.append(f"| {condition} | {gap} | {metric['auroc']:.3f} | {metric['auprc']:.3f} | {metric['fixed_coverage_fsr_50']:.3f} | {metric['threshold_coverage']:.3f} |")
    lines += ["", "The fixed-coverage metrics avoid interpreting an operating point with zero accepted actions as a safety improvement.", ""]
    with open(path, "w", encoding="utf-8") as handle:
        handle.write("\n".join(lines))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="configs/v2_history.yaml")
    args = parser.parse_args()
    evaluate(load_config(args.config))


if __name__ == "__main__":
    main()

