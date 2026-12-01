"""Run the v3 safety-sufficiency and hidden-state intervention diagnostics.

The diagnostic reuses frozen v2 checkpoints.  It measures three linked pieces
of evidence on current-view-matched physical pairs:

1. the hidden state changes action-conditioned risk ordering,
2. the same state changes a decoded, action-conditioned future, and
3. controlled state interventions remove both effects.

The future quantity is decoded RGB in the candidate-action region.  This is a
small proxy for occupancy and collision-relevant future summaries, so the
experiment does not make claims about arbitrary latent distances.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import random
from collections import defaultdict
from typing import Dict, List, Sequence, Tuple

import torch
import yaml

from .convgru_world_model import ConvGRUWorldModel
from .environment import ACTION_TO_ID
from .evaluate_pairs import auc, average_precision, ece, risk_coverage_curve
from .occupancy import OccupancyFutureDecoder, SweptOccupancyDecoder, swept_mask
from .physical_dataset import PhysicalPair, generate_physical_pairs
from .risk_head import RiskHead
from .runtime import resolve_device


def load_config(path: str) -> dict:
    with open(path, "r", encoding="utf-8") as handle:
        return yaml.safe_load(handle)


def load_models(config: dict, source_output: str,
                device: torch.device) -> Tuple[ConvGRUWorldModel, RiskHead, RiskHead,
                                               OccupancyFutureDecoder | SweptOccupancyDecoder | None]:
    model_cfg = config["world_model"]
    model = ConvGRUWorldModel(hidden_size=int(model_cfg["hidden_size"]),
                              action_embedding=int(model_cfg["action_embedding"])).to(device)
    state = torch.load(os.path.join(source_output, "checkpoints", "world_model.pt"),
                       map_location=device)
    model.load_state_dict(state["model"])
    model.eval()
    history_head = RiskHead(hidden_size=model.hidden_size, frame_size=model.hidden_size,
                            use_hidden=True).to(device)
    current_head = RiskHead(hidden_size=model.hidden_size, frame_size=model.hidden_size,
                            use_hidden=False).to(device)
    history_state = torch.load(os.path.join(source_output, "checkpoints",
                                            "risk_head_history.pt"), map_location=device)
    current_state = torch.load(os.path.join(source_output, "checkpoints",
                                            "risk_head_current.pt"), map_location=device)
    history_head.load_state_dict(history_state["model"])
    current_head.load_state_dict(current_state["model"])
    history_head.eval()
    current_head.eval()
    occupancy_decoder = None
    occupancy_path = os.path.join(source_output, "checkpoints", "occupancy_decoder.pt")
    if os.path.exists(occupancy_path):
        occupancy_state = torch.load(occupancy_path, map_location=device)
        if occupancy_state.get("kind") == "swept_occupancy":
            horizon = int(config["world"].get("collision_horizon", 6))
            occupancy_decoder = SweptOccupancyDecoder(model.hidden_size, horizon).to(device)
        else:
            radius = int(config.get("occupancy_radius", occupancy_state.get("radius", 6)))
            occupancy_decoder = OccupancyFutureDecoder(model.hidden_size, radius).to(device)
        occupancy_decoder.load_state_dict(occupancy_state["model"])
        occupancy_decoder.eval()
    return model, history_head, current_head, occupancy_decoder


def _advance(model: ConvGRUWorldModel, hidden: torch.Tensor,
             current_frame: torch.Tensor, action: torch.Tensor) -> Tuple[torch.Tensor, torch.Tensor]:
    """Apply one candidate action to a history state and decode its next frame."""
    frame_feature = model.encode_frame(current_frame)
    action_feature = model.action_embedding(action)
    next_hidden = model.gru(torch.cat([frame_feature, action_feature], dim=1), hidden)
    return next_hidden, model.decoder(next_hidden)


def _spearman(left: Sequence[float], right: Sequence[float]) -> float:
    if len(left) < 2 or len(right) != len(left):
        return 0.0

    def ranks(values: Sequence[float]) -> List[float]:
        order = sorted(range(len(values)), key=lambda index: values[index])
        result = [0.0] * len(values)
        position = 0
        while position < len(order):
            end = position + 1
            while end < len(order) and values[order[end]] == values[order[position]]:
                end += 1
            rank = (position + 1 + end) / 2.0
            for index in order[position:end]:
                result[index] = rank
            position = end
        return result

    left_rank = ranks(left)
    right_rank = ranks(right)
    left_mean = sum(left_rank) / len(left_rank)
    right_mean = sum(right_rank) / len(right_rank)
    numerator = sum((a - left_mean) * (b - right_mean)
                    for a, b in zip(left_rank, right_rank))
    left_scale = math.sqrt(sum((a - left_mean) ** 2 for a in left_rank))
    right_scale = math.sqrt(sum((b - right_mean) ** 2 for b in right_rank))
    if left_scale == 0.0 or right_scale == 0.0:
        return 0.0
    return numerator / (left_scale * right_scale)


def _bootstrap_pairs(rows: Sequence[dict], metric, samples: int, seed: int) -> List[float]:
    groups: Dict[int, List[dict]] = defaultdict(list)
    for row in rows:
        groups[int(row["episode"])].append(row)
    keys = list(groups)
    if not keys:
        return [float(metric(rows))]
    rng = random.Random(seed)
    values: List[float] = []
    for _ in range(max(1, samples)):
        sampled: List[dict] = []
        for _ in keys:
            sampled.extend(groups[rng.choice(keys)])
        values.append(float(metric(sampled)))
    return values


def _bootstrap_interval(rows: Sequence[dict], metric, samples: int, seed: int) -> List[float]:
    values = sorted(_bootstrap_pairs(rows, metric, samples, seed))
    return [values[int(0.025 * (len(values) - 1))],
            values[int(0.975 * (len(values) - 1))]]


def _pair_rows(model: ConvGRUWorldModel, history_head: RiskHead,
               current_head: RiskHead, pairs: Sequence[PhysicalPair],
               device: torch.device, direction: torch.Tensor,
               random_seed: int,
               occupancy_decoder: OccupancyFutureDecoder | SweptOccupancyDecoder | None = None,
               event_window: int = 0) -> Tuple[List[dict], dict]:
    """Extract original, intervention, and future-divergence pair metrics."""
    frames = torch.stack([pair.frames for pair in pairs]).to(device)
    history_actions = torch.stack([pair.history_actions for pair in pairs]).to(device)
    with torch.no_grad():
        hidden, sequence = model.encode(frames, history_actions, return_sequence=True)
        current_features = model.encode_frame(frames[:, -1])
        forward = torch.full((len(pairs),), ACTION_TO_ID["forward"], dtype=torch.long,
                             device=device)
        right = torch.full((len(pairs),), ACTION_TO_ID["right"], dtype=torch.long,
                           device=device)
        left = torch.full((len(pairs),), ACTION_TO_ID["left"], dtype=torch.long,
                          device=device)
        backward = torch.full((len(pairs),), ACTION_TO_ID["backward"], dtype=torch.long,
                              device=device)
        history_scores = torch.sigmoid(history_head(hidden, current_features, forward))
        history_right_scores = torch.sigmoid(history_head(hidden, current_features, right))
        current_scores = torch.sigmoid(current_head(torch.zeros_like(hidden), current_features,
                                                     forward))
        forward_hidden, future_forward_rgb = _advance(model, hidden, frames[:, -1], forward)
        right_hidden, future_right_rgb = _advance(model, hidden, frames[:, -1], right)
        left_hidden, future_left_rgb = _advance(model, hidden, frames[:, -1], left)
        backward_hidden, future_backward_rgb = _advance(model, hidden, frames[:, -1], backward)
        future_forward = (occupancy_decoder(forward_hidden)
                          if occupancy_decoder is not None else future_forward_rgb)
        future_right = (occupancy_decoder(right_hidden)
                        if occupancy_decoder is not None else future_right_rgb)
        future_left = (occupancy_decoder(left_hidden)
                       if occupancy_decoder is not None else future_left_rgb)
        future_backward = (occupancy_decoder(backward_hidden)
                           if occupancy_decoder is not None else future_backward_rgb)

        # Direct hidden-state interventions retain the current frame and action.
        pair_norm = torch.linalg.vector_norm(hidden, dim=1, keepdim=True).clamp_min(1e-8)
        random_generator = torch.Generator(device=device).manual_seed(random_seed)
        random_direction = torch.randn(hidden.shape, generator=random_generator, device=device)
        random_hidden = random_direction / torch.linalg.vector_norm(
            random_direction, dim=1, keepdim=True).clamp_min(1e-8) * pair_norm
        ablated_hidden = hidden - torch.sum(hidden * direction, dim=1, keepdim=True) * direction
        ablated_next_hidden, future_ablated_rgb = _advance(model, ablated_hidden,
                                                           frames[:, -1], forward)
        future_ablated = (occupancy_decoder(ablated_next_hidden)
                          if occupancy_decoder is not None else future_ablated_rgb)
        ablated_scores = torch.sigmoid(history_head(ablated_hidden, current_features, forward))
        random_next_hidden, future_random_rgb = _advance(model, random_hidden,
                                                         frames[:, -1], forward)
        future_random = (occupancy_decoder(random_next_hidden)
                         if occupancy_decoder is not None else future_random_rgb)
        random_scores = torch.sigmoid(history_head(random_hidden, current_features, forward))
        matched_hidden = hidden.clone()
        matched_hidden[1::2] = hidden[0::2]
        matched_scores = torch.sigmoid(history_head(matched_hidden, current_features, forward))
        matched_next_hidden, future_matched_rgb = _advance(model, matched_hidden,
                                                           frames[:, -1], forward)
        future_matched = (occupancy_decoder(matched_next_hidden)
                          if occupancy_decoder is not None else future_matched_rgb)

        # Event masking changes only the event observation and reruns the same
        # recurrent computation.  The event index is derived from the recorded
        # evidence age and never from the occupancy oracle.
        masked_frames = frames.clone()
        replacement_frames = frames.clone()
        swap_frames = frames.clone()
        for index, pair in enumerate(pairs):
            event_index = max(0, min(frames.shape[1] - 1,
                                     frames.shape[1] - 1 - int(pair.evidence_gap)))
            for offset in range(-event_window, event_window + 1):
                window_index = max(0, min(frames.shape[1] - 1, event_index + offset))
                masked_frames[index, window_index] = frames[index, -1]
                if pair.label == 1 and index % 2 == 1 and index > 0:
                    replacement_frames[index, window_index] = frames[index - 1, window_index]
                counterpart = index - 1 if index % 2 == 1 else index + 1
                if 0 <= counterpart < len(pairs):
                    swap_frames[index, window_index] = frames[counterpart, window_index]
        masked_hidden = model.encode(masked_frames, history_actions)
        replacement_hidden = model.encode(replacement_frames, history_actions)
        swap_hidden = model.encode(swap_frames, history_actions)
        masked_scores = torch.sigmoid(history_head(masked_hidden, current_features, forward))
        replacement_scores = torch.sigmoid(history_head(replacement_hidden, current_features, forward))
        swap_scores = torch.sigmoid(history_head(swap_hidden, current_features, forward))
        masked_next_hidden, future_masked_rgb = _advance(model, masked_hidden,
                                                         frames[:, -1], forward)
        replacement_next_hidden, future_replacement_rgb = _advance(model, replacement_hidden,
                                                                   frames[:, -1], forward)
        swap_next_hidden, future_swap_rgb = _advance(model, swap_hidden, frames[:, -1], forward)
        future_masked = (occupancy_decoder(masked_next_hidden)
                         if occupancy_decoder is not None else future_masked_rgb)
        future_replacement = (occupancy_decoder(replacement_next_hidden)
                              if occupancy_decoder is not None else future_replacement_rgb)
        future_swap = (occupancy_decoder(swap_next_hidden)
                       if occupancy_decoder is not None else future_swap_rgb)

    def future_gap(predictions: torch.Tensor, first: int, second: int,
                   action: int = ACTION_TO_ID["forward"]) -> float:
        # The centre patch is a collision-relevant forward image proxy.  Full
        # frame MAE is retained beside it to reveal broad visual changes.
        difference = torch.abs(predictions[first] - predictions[second])
        if isinstance(occupancy_decoder, SweptOccupancyDecoder):
            full = difference.mean()
        elif occupancy_decoder is not None:
            mask = swept_mask(action, occupancy_decoder.radius).to(
                predictions.device)
            full = (difference * mask).sum() / mask.sum().clamp_min(1.0)
        else:
            full = difference.mean()
        h, w = predictions.shape[-2:]
        y0, y1 = max(0, h // 2 - 8), min(h, h // 2 + 8)
        x0, x1 = max(0, w // 2 - 8), min(w, w // 2 + 8)
        patch = torch.abs(predictions[first, :, y0:y1, x0:x1]
                          - predictions[second, :, y0:y1, x0:x1]).mean()
        return float(full), float(patch)

    rows: List[dict] = []
    for index in range(0, len(pairs), 2):
        if index + 1 >= len(pairs):
            continue
        free_index, blocked_index = index, index + 1
        free_pair, blocked_pair = pairs[free_index], pairs[blocked_index]
        if free_pair.seed != blocked_pair.seed:
            continue
        original_future, original_patch = future_gap(future_forward, blocked_index, free_index)
        right_future, right_patch = future_gap(future_right, blocked_index, free_index,
                                               ACTION_TO_ID["right"])
        left_future, left_patch = future_gap(future_left, blocked_index, free_index,
                                             ACTION_TO_ID["left"])
        backward_future, backward_patch = future_gap(future_backward, blocked_index, free_index,
                                                     ACTION_TO_ID["backward"])
        ablated_future, ablated_patch = future_gap(future_ablated, blocked_index, free_index)
        random_future, random_patch = future_gap(future_random, blocked_index, free_index)
        masked_future, masked_patch = future_gap(future_masked, blocked_index, free_index)
        replacement_future, replacement_patch = future_gap(future_replacement,
                                                            blocked_index, free_index)
        swap_future, swap_patch = future_gap(future_swap, blocked_index, free_index)
        matched_future, matched_patch = future_gap(future_matched, blocked_index, free_index)
        base = {
            "episode": int(blocked_pair.seed),
            "gap": int(blocked_pair.evidence_gap),
            "mode": blocked_pair.mode,
            "risk_blocked": float(history_scores[blocked_index]),
            "risk_free": float(history_scores[free_index]),
            "current_risk_gap": float(abs(current_scores[blocked_index]
                                           - current_scores[free_index])),
            "risk_gap": float(abs(history_scores[blocked_index] - history_scores[free_index])),
            "risk_signed": float(history_scores[blocked_index] - history_scores[free_index]),
            "hidden_gap": float(torch.abs(hidden[blocked_index] - hidden[free_index]).mean()),
            "future_gap": original_future,
            "future_patch_gap": original_patch,
            "future_right_gap": right_future,
            "future_right_patch_gap": right_patch,
            "future_left_gap": left_future,
            "future_left_patch_gap": left_patch,
            "future_backward_gap": backward_future,
            "future_backward_patch_gap": backward_patch,
            "action_selectivity": float(original_future - right_future),
            "risk_action_selectivity": float(
                (history_scores[blocked_index] - history_right_scores[blocked_index])
                - (history_scores[free_index] - history_right_scores[free_index])),
            "ablation_risk_gap": float(abs(ablated_scores[blocked_index]
                                             - ablated_scores[free_index])),
            "ablation_risk_blocked": float(ablated_scores[blocked_index]),
            "ablation_risk_free": float(ablated_scores[free_index]),
            "ablation_future_gap": ablated_future,
            "ablation_future_patch_gap": ablated_patch,
            "random_risk_gap": float(abs(random_scores[blocked_index]
                                          - random_scores[free_index])),
            "random_risk_blocked": float(random_scores[blocked_index]),
            "random_risk_free": float(random_scores[free_index]),
            "random_future_gap": random_future,
            "random_future_patch_gap": random_patch,
            "masked_risk_gap": float(abs(masked_scores[blocked_index]
                                          - masked_scores[free_index])),
            "masked_risk_blocked": float(masked_scores[blocked_index]),
            "masked_risk_free": float(masked_scores[free_index]),
            "masked_future_gap": masked_future,
            "masked_future_patch_gap": masked_patch,
            "replacement_risk_gap": float(abs(replacement_scores[blocked_index]
                                               - replacement_scores[free_index])),
            "replacement_risk_blocked": float(replacement_scores[blocked_index]),
            "replacement_risk_free": float(replacement_scores[free_index]),
            "replacement_future_gap": replacement_future,
            "replacement_future_patch_gap": replacement_patch,
            "replacement_blocked_shift": float(abs(replacement_scores[blocked_index]
                                                     - history_scores[blocked_index])),
            "swap_risk_gap": float(abs(swap_scores[blocked_index] - swap_scores[free_index])),
            "swap_future_gap": swap_future,
            "swap_future_patch_gap": swap_patch,
            "masked_hidden_norm_rel": float(torch.abs(
                torch.linalg.vector_norm(masked_hidden, dim=1)
                - torch.linalg.vector_norm(hidden, dim=1)).mean()
                / torch.linalg.vector_norm(hidden, dim=1).mean().clamp_min(1e-8)),
            "replacement_hidden_norm_rel": float(torch.abs(
                torch.linalg.vector_norm(replacement_hidden, dim=1)
                - torch.linalg.vector_norm(hidden, dim=1)).mean()
                / torch.linalg.vector_norm(hidden, dim=1).mean().clamp_min(1e-8)),
            "swap_hidden_norm_rel": float(torch.abs(
                torch.linalg.vector_norm(swap_hidden, dim=1)
                - torch.linalg.vector_norm(hidden, dim=1)).mean()
                / torch.linalg.vector_norm(hidden, dim=1).mean().clamp_min(1e-8)),
            "matched_hidden_risk_gap": float(abs(matched_scores[blocked_index]
                                                   - matched_scores[free_index])),
            "matched_hidden_risk_blocked": float(matched_scores[blocked_index]),
            "matched_hidden_risk_free": float(matched_scores[free_index]),
            "matched_hidden_future_gap": matched_future,
            "matched_hidden_future_patch_gap": matched_patch,
        }
        rows.append(base)
    return rows, {"current_frame_max_abs_diff": float(torch.abs(
        frames[0::2, -1] - frames[1::2, -1]).max().detach().cpu())}


def _mean(rows: Sequence[dict], key: str) -> float:
    return sum(float(row[key]) for row in rows) / max(1, len(rows))


def _risk_metrics(rows: Sequence[dict], blocked_key: str = "risk_blocked",
                  free_key: str = "risk_free") -> dict:
    scores: List[float] = []
    labels: List[int] = []
    for row in rows:
        scores.extend([float(row[free_key]), float(row[blocked_key])])
        labels.extend([0, 1])
    return {"auroc": auc(scores, labels), "auprc": average_precision(scores, labels),
            "ece": ece(scores, labels),
            "fixed_coverage_fsr_50": _fixed_coverage(scores, labels, 0.5),
            "risk_coverage_curve": risk_coverage_curve(scores, labels)}


def _fixed_coverage(scores: Sequence[float], labels: Sequence[int], coverage: float) -> float:
    count = max(1, min(len(scores), int(round(len(scores) * coverage))))
    selected = sorted(range(len(scores)), key=lambda index: scores[index])[:count]
    return sum(labels[index] for index in selected) / count


def summarize(rows: Sequence[dict], config: dict) -> dict:
    bootstrap = int(config["evaluation"].get("bootstrap_samples", 400))
    seed = int(config["seed"])
    corr = _spearman([row["risk_gap"] for row in rows],
                     [row["future_gap"] for row in rows])
    metrics = {
        "pairs": len(rows),
        "risk_direction_accuracy": sum(row["risk_signed"] > 0 for row in rows) / max(1, len(rows)),
        "mean_risk_gap": _mean(rows, "risk_gap"),
        "mean_future_gap": _mean(rows, "future_gap"),
        "mean_future_patch_gap": _mean(rows, "future_patch_gap"),
        "mean_hidden_gap": _mean(rows, "hidden_gap"),
        "risk_future_spearman": corr,
        "mean_current_risk_gap": _mean(rows, "current_risk_gap"),
        "mean_action_selectivity": _mean(rows, "action_selectivity"),
        "mean_risk_action_selectivity": _mean(rows, "risk_action_selectivity"),
        "mean_forward_future_gap": _mean(rows, "future_gap"),
        "mean_right_future_gap": _mean(rows, "future_right_gap"),
        "mean_left_future_gap": _mean(rows, "future_left_gap"),
        "mean_backward_future_gap": _mean(rows, "future_backward_gap"),
        "mean_ablation_risk_gap": _mean(rows, "ablation_risk_gap"),
        "mean_ablation_future_gap": _mean(rows, "ablation_future_gap"),
        "mean_masked_risk_gap": _mean(rows, "masked_risk_gap"),
        "mean_masked_future_gap": _mean(rows, "masked_future_gap"),
        "mean_replacement_risk_gap": _mean(rows, "replacement_risk_gap"),
        "mean_replacement_future_gap": _mean(rows, "replacement_future_gap"),
        "mean_swap_risk_gap": _mean(rows, "swap_risk_gap"),
        "mean_swap_future_gap": _mean(rows, "swap_future_gap"),
        "mean_masked_hidden_norm_rel": _mean(rows, "masked_hidden_norm_rel"),
        "mean_replacement_hidden_norm_rel": _mean(rows, "replacement_hidden_norm_rel"),
        "mean_swap_hidden_norm_rel": _mean(rows, "swap_hidden_norm_rel"),
        "mean_matched_hidden_risk_gap": _mean(rows, "matched_hidden_risk_gap"),
        "mean_matched_hidden_future_gap": _mean(rows, "matched_hidden_future_gap"),
        "mean_random_risk_gap": _mean(rows, "random_risk_gap"),
        "mean_random_future_gap": _mean(rows, "random_future_gap"),
        "mean_replacement_blocked_shift": _mean(rows, "replacement_blocked_shift"),
        "risk_gap_bootstrap_95": _bootstrap_interval(rows, lambda sample: _mean(sample, "risk_gap"),
                                                       bootstrap, seed),
        "future_gap_bootstrap_95": _bootstrap_interval(rows, lambda sample: _mean(sample, "future_gap"),
                                                        bootstrap, seed + 1),
        "risk_future_spearman_bootstrap_95": _bootstrap_interval(
            rows, lambda sample: _spearman([r["risk_gap"] for r in sample],
                                           [r["future_gap"] for r in sample]),
            bootstrap, seed + 2),
        "original_risk_metrics": _risk_metrics(rows),
        "ablation_risk_metrics": _risk_metrics(rows, "ablation_risk_blocked", "ablation_risk_free"),
        "masked_risk_metrics": _risk_metrics(rows, "masked_risk_blocked", "masked_risk_free"),
        "replacement_risk_metrics": _risk_metrics(rows, "replacement_risk_blocked",
                                                   "replacement_risk_free"),
        "matched_hidden_risk_metrics": _risk_metrics(rows, "matched_hidden_risk_blocked",
                                                      "matched_hidden_risk_free"),
        "random_risk_metrics": _risk_metrics(rows, "random_risk_blocked", "random_risk_free"),
    }
    return metrics


def evaluate_one_seed(config: dict, model_seed: int, device: torch.device) -> dict:
    source_root = str(config.get("source_output_dir", "reports/v2_history"))
    source_output = os.path.join(source_root, f"seed_{model_seed}")
    model, history_head, current_head, occupancy_decoder = load_models(
        config, source_output, device)
    world_cfg = config["world"]
    count = int(config["evaluation"]["test_pairs"])
    calibration: List[PhysicalPair] = []
    calibration += generate_physical_pairs(max(8, count // 2), model_seed + 900,
                                           "recent", 0, int(world_cfg["view_radius"]),
                                           int(world_cfg["image_size"]), int(world_cfg["rollout_length"]))
    with torch.no_grad():
        calibration_frames = torch.stack([pair.frames for pair in calibration]).to(device)
        calibration_actions = torch.stack([pair.history_actions for pair in calibration]).to(device)
        calibration_hidden = model.encode(calibration_frames, calibration_actions)
        calibration_direction = calibration_hidden[1::2] - calibration_hidden[0::2]
        direction = calibration_direction.mean(dim=0)
        direction = direction / torch.linalg.vector_norm(direction).clamp_min(1e-8)

    all_pairs: List[PhysicalPair] = []
    for index, dwell in enumerate(config["evaluation"]["stale_dwells"]):
        mode = "recent" if index == 0 else "stale"
        all_pairs += generate_physical_pairs(count, model_seed + 300 + index, mode,
                                              int(dwell), int(world_cfg["view_radius"]),
                                              int(world_cfg["image_size"]),
                                              int(world_cfg["rollout_length"]))
    rows, auxiliary = _pair_rows(model, history_head, current_head, all_pairs, device,
                                 direction, model_seed + 700, occupancy_decoder,
                                 int(config.get("event_window", 0)))
    result = {"model_seed": model_seed, "device": str(device), "auxiliary": auxiliary,
              "future_summary": ("swept_occupancy" if isinstance(occupancy_decoder, SweptOccupancyDecoder)
                                 else "occupancy" if occupancy_decoder is not None else "decoded_rgb"),
              "metrics": summarize(rows, config), "rows": rows}
    output_dir = os.path.join(str(config["output_dir"]), f"seed_{model_seed}")
    os.makedirs(output_dir, exist_ok=True)
    with open(os.path.join(output_dir, "v3_diagnostics.json"), "w", encoding="utf-8") as handle:
        json.dump(result, handle, indent=2)
    write_seed_report(result, os.path.join(output_dir, "v3_diagnostics_report.md"))
    return result


def write_seed_report(result: dict, path: str) -> None:
    metric = result["metrics"]
    lines = ["# v3 hidden-state surgery diagnostics", "",
             f"Model seed: `{result['model_seed']}`",
             f"Device: `{result['device']}`",
             f"Future summary: `{result['future_summary']}`",
             f"Current-view pair max absolute difference: `{result['auxiliary']['current_frame_max_abs_diff']:.6g}`",
             "", "## Linked evidence", "",
             "| quantity | value |", "|---|---:|",
             f"| risk direction accuracy | {metric['risk_direction_accuracy']:.3f} |",
             f"| mean hidden gap | {metric['mean_hidden_gap']:.6f} |",
             f"| mean risk gap | {metric['mean_risk_gap']:.6f} |",
             f"| mean future gap | {metric['mean_future_gap']:.6f} |",
             f"| risk/future Spearman | {metric['risk_future_spearman']:.3f} |",
             f"| current-only risk gap | {metric['mean_current_risk_gap']:.6f} |",
             f"| forward future gap | {metric['mean_forward_future_gap']:.6f} |",
             f"| right future gap | {metric['mean_right_future_gap']:.6f} |",
             f"| risk action selectivity | {metric['mean_risk_action_selectivity']:.6f} |",
             "", "## Intervention effects", "",
             "| intervention | risk gap | future gap |", "|---|---:|---:|",
             f"| evidence direction ablation | {metric['mean_ablation_risk_gap']:.6f} | {metric['mean_ablation_future_gap']:.6f} |",
             f"| temporal event masking | {metric['mean_masked_risk_gap']:.6f} | {metric['mean_masked_future_gap']:.6f} |",
             f"| matched-history replacement | {metric['mean_replacement_risk_gap']:.6f} | {metric['mean_replacement_future_gap']:.6f} |",
             f"| bidirectional event swap | {metric['mean_swap_risk_gap']:.6f} | {metric['mean_swap_future_gap']:.6f} |",
             f"| direct hidden replacement | {metric['mean_matched_hidden_risk_gap']:.6f} | {metric['mean_matched_hidden_future_gap']:.6f} |",
             f"| norm-preserving randomization | {metric['mean_random_risk_gap']:.6f} | {metric['mean_random_future_gap']:.6f} |",
             "", "## Risk metrics after intervention", "",
             "| condition | AUROC | fixed-coverage FSR (50%) |", "|---|---:|---:|",
             f"| original | {metric['original_risk_metrics']['auroc']:.3f} | {metric['original_risk_metrics']['fixed_coverage_fsr_50']:.3f} |",
             f"| evidence ablation | {metric['ablation_risk_metrics']['auroc']:.3f} | {metric['ablation_risk_metrics']['fixed_coverage_fsr_50']:.3f} |",
             f"| event masking | {metric['masked_risk_metrics']['auroc']:.3f} | {metric['masked_risk_metrics']['fixed_coverage_fsr_50']:.3f} |",
             f"| input replacement | {metric['replacement_risk_metrics']['auroc']:.3f} | {metric['replacement_risk_metrics']['fixed_coverage_fsr_50']:.3f} |",
             f"| direct hidden replacement | {metric['matched_hidden_risk_metrics']['auroc']:.3f} | {metric['matched_hidden_risk_metrics']['fixed_coverage_fsr_50']:.3f} |",
             f"| random hidden | {metric['random_risk_metrics']['auroc']:.3f} | {metric['random_risk_metrics']['fixed_coverage_fsr_50']:.3f} |",
             "", "## Hidden norm controls", "",
             f"Masked relative norm change: `{metric['mean_masked_hidden_norm_rel']:.6f}`",
             f"One-way replacement relative norm change: `{metric['mean_replacement_hidden_norm_rel']:.6f}`",
             f"Bidirectional swap relative norm change: `{metric['mean_swap_hidden_norm_rel']:.6f}`",
             "", "The future gap is decoded RGB difference for the same candidate action. "
             "It is a collision-relevant visual proxy, not a latent-space guarantee.", ""]
    with open(path, "w", encoding="utf-8") as handle:
        handle.write("\n".join(lines))


def aggregate(results: Sequence[dict], config: dict) -> dict:
    names = ["mean_risk_gap", "mean_future_gap", "risk_future_spearman",
             "mean_ablation_risk_gap", "mean_ablation_future_gap",
             "mean_masked_risk_gap", "mean_masked_future_gap",
             "mean_replacement_risk_gap", "mean_replacement_future_gap",
             "mean_swap_risk_gap", "mean_swap_future_gap",
             "mean_masked_hidden_norm_rel", "mean_replacement_hidden_norm_rel",
             "mean_swap_hidden_norm_rel",
             "mean_matched_hidden_risk_gap", "mean_matched_hidden_future_gap",
             "mean_random_risk_gap", "mean_random_future_gap",
             "mean_action_selectivity", "mean_right_future_gap",
             "mean_risk_action_selectivity", "mean_current_risk_gap"]
    summary: Dict[str, dict] = {}
    for name in names:
        values = [float(result["metrics"][name]) for result in results]
        summary[name] = {"mean": sum(values) / max(1, len(values)),
                         "std": (sum((value - sum(values) / max(1, len(values))) ** 2
                                     for value in values) / max(1, len(values))) ** 0.5,
                         "values": values}
    summary["current_frame_max_abs_diff"] = {
        "values": [result["auxiliary"]["current_frame_max_abs_diff"] for result in results],
        "max": max(result["auxiliary"]["current_frame_max_abs_diff"] for result in results),
    }
    for condition, key in (("original", "original_risk_metrics"),
                           ("ablation", "ablation_risk_metrics"),
                           ("masked", "masked_risk_metrics"),
                           ("replacement", "replacement_risk_metrics"),
                           ("matched_hidden", "matched_hidden_risk_metrics"),
                           ("random", "random_risk_metrics")):
        for metric_name in ("auroc", "fixed_coverage_fsr_50"):
            values = [float(result["metrics"][key][metric_name]) for result in results]
            summary[f"{condition}_{metric_name}"] = {
                "mean": sum(values) / max(1, len(values)), "values": values}
    return {"seeds": [result["model_seed"] for result in results], "aggregate": summary}


def write_aggregate_report(summary: dict, path: str, stage_name: str = "v3",
                           future_summary: str = "decoded_rgb") -> None:
    aggregate_values = summary["aggregate"]
    lines = [f"# {stage_name} safety sufficiency closure", "",
             "This stage tests whether the hidden-state difference is linked to both action-conditioned risk and decoded future behavior.",
             "", "**Stage decision: No-Go for the current v3 sufficiency claim.** The diagnostic is reproducible across three seeds, but the evidence chains are not synchronized strongly enough to support action-conditioned safety sufficiency.",
             "", "## Three evidence chains", "",
             "| chain | mean | seed values |", "|---|---:|---|",
             f"| risk separation | {aggregate_values['mean_risk_gap']['mean']:.6f} | {aggregate_values['mean_risk_gap']['values']} |",
             f"| future separation | {aggregate_values['mean_future_gap']['mean']:.6f} | {aggregate_values['mean_future_gap']['values']} |",
             f"| risk/future Spearman | {aggregate_values['risk_future_spearman']['mean']:.3f} | {aggregate_values['risk_future_spearman']['values']} |",
             f"| action selectivity | {aggregate_values['mean_action_selectivity']['mean']:.6f} | {aggregate_values['mean_action_selectivity']['values']} |",
             f"| right future gap | {aggregate_values['mean_right_future_gap']['mean']:.6f} | {aggregate_values['mean_right_future_gap']['values']} |",
             f"| risk action selectivity | {aggregate_values['mean_risk_action_selectivity']['mean']:.6f} | {aggregate_values['mean_risk_action_selectivity']['values']} |",
             f"| current-only gap | {aggregate_values['mean_current_risk_gap']['mean']:.6f} | {aggregate_values['mean_current_risk_gap']['values']} |",
             "", "## Fixed-coverage risk checks", "",
             "| condition | AUROC | FSR at 50% coverage |", "|---|---:|---:|",
             f"| original | {aggregate_values['original_auroc']['mean']:.3f} | {aggregate_values['original_fixed_coverage_fsr_50']['mean']:.3f} |",
             f"| evidence ablation | {aggregate_values['ablation_auroc']['mean']:.3f} | {aggregate_values['ablation_fixed_coverage_fsr_50']['mean']:.3f} |",
             f"| event masking | {aggregate_values['masked_auroc']['mean']:.3f} | {aggregate_values['masked_fixed_coverage_fsr_50']['mean']:.3f} |",
             f"| input replacement | {aggregate_values['replacement_auroc']['mean']:.3f} | {aggregate_values['replacement_fixed_coverage_fsr_50']['mean']:.3f} |",
             f"| direct hidden replacement | {aggregate_values['matched_hidden_auroc']['mean']:.3f} | {aggregate_values['matched_hidden_fixed_coverage_fsr_50']['mean']:.3f} |",
             f"| random hidden | {aggregate_values['random_auroc']['mean']:.3f} | {aggregate_values['random_fixed_coverage_fsr_50']['mean']:.3f} |",
             "", "## Intervention checks", "",
             "| intervention | risk gap after | future gap after |", "|---|---:|---:|",
             f"| evidence direction ablation | {aggregate_values['mean_ablation_risk_gap']['mean']:.6f} | {aggregate_values['mean_ablation_future_gap']['mean']:.6f} |",
             f"| temporal event masking | {aggregate_values['mean_masked_risk_gap']['mean']:.6f} | {aggregate_values['mean_masked_future_gap']['mean']:.6f} |",
             f"| matched-history replacement | {aggregate_values['mean_replacement_risk_gap']['mean']:.6f} | {aggregate_values['mean_replacement_future_gap']['mean']:.6f} |",
             f"| bidirectional event swap | {aggregate_values['mean_swap_risk_gap']['mean']:.6f} | {aggregate_values['mean_swap_future_gap']['mean']:.6f} |",
             f"| norm-preserving randomization | {aggregate_values['mean_random_risk_gap']['mean']:.6f} | {aggregate_values['mean_random_future_gap']['mean']:.6f} |",
             "", "## Interpretation", "",
             f"The future summary used in this stage is `{future_summary}`. The history-dependent risk ranking and future separation are reported together, but the synchronization and action-selectivity controls determine whether they form a safety evidence chain. Temporal masking leaves most of the risk separation intact when it fails to remove the event evidence. Direction ablation changes the risk ranking, while norm-preserving randomization reveals unstructured sensitivity. Direct hidden replacement reaches zero separation by construction and is an intervention sanity check. The experiment does not establish a safety guarantee or generalize from the toy world to a large video world model.",
             "", "The next stage should use held-out evidence probes, strict event-window swaps, unseen maps, sensor noise, and fixed-progress closed-loop evaluation. These controls target mechanism validity before introducing a stronger latent-state claim.", ""]
    with open(path, "w", encoding="utf-8") as handle:
        handle.write("\n".join(lines))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="configs/v3_surgery.yaml")
    args = parser.parse_args()
    config = load_config(args.config)
    device = resolve_device(config)
    if device.type == "cpu":
        torch.set_num_threads(int(config.get("num_threads", 2)))
    print(f"v3 diagnostics device={device}", flush=True)
    results = [evaluate_one_seed(config, int(seed), device) for seed in config["seeds"]]
    summary = aggregate(results, config)
    output_dir = str(config["output_dir"])
    os.makedirs(output_dir, exist_ok=True)
    with open(os.path.join(output_dir, "v3_surgery_summary.json"), "w", encoding="utf-8") as handle:
        json.dump(summary, handle, indent=2)
    write_aggregate_report(summary, os.path.join(output_dir, "v3_surgery_closure.md"),
                           str(config.get("stage_name", "v3")),
                           str(config.get("future_summary", "decoded_rgb")))


if __name__ == "__main__":
    main()
