"""Evaluate content and action controls for the v3 safety-evidence claim."""

from __future__ import annotations

import argparse
import json
import os
from typing import Dict, List, Sequence

import torch

from .environment import ACTION_TO_ID
from .evaluate_v3_ood import paired_noise
from .physical_dataset import PhysicalPair, generate_physical_pairs
from .runtime import resolve_device
from .v3_diagnostics import _risk_metrics, load_config, load_models


def _future_gap(left: torch.Tensor, right: torch.Tensor) -> float:
    return float(torch.abs(left - right).mean().detach().cpu())


def _pair_rows(scores: torch.Tensor, future: torch.Tensor,
               pairs: Sequence[PhysicalPair], name: str) -> List[dict]:
    rows: List[dict] = []
    for index in range(0, len(pairs), 2):
        if index + 1 >= len(pairs):
            continue
        rows.append({
            "episode": int(pairs[index].seed),
            "risk_free": float(scores[index]),
            "risk_blocked": float(scores[index + 1]),
            f"{name}_future_gap": _future_gap(future[index + 1], future[index]),
        })
    return rows


def _content_permuted_frames(frames: torch.Tensor, pairs: Sequence[PhysicalPair],
                             event_window: int) -> torch.Tensor:
    """Replace ordinary pre-event content while preserving the safety event and tail."""
    output = frames.clone()
    by_key: Dict[tuple, List[int]] = {}
    for index, pair in enumerate(pairs):
        by_key.setdefault((int(pair.label), pair.mode), []).append(index)
    for indices in by_key.values():
        if len(indices) < 2:
            continue
        for position, index in enumerate(indices):
            source = indices[(position + 1) % len(indices)]
            event_index = frames.shape[1] - 1 - int(pairs[index].evidence_gap)
            prefix_end = max(0, event_index - int(event_window))
            output[index, :prefix_end] = frames[source, :prefix_end]
    return output


def _merge_rows(base: List[dict], extra: List[dict]) -> List[dict]:
    extra_by_episode = {row["episode"]: row for row in extra}
    output = []
    for row in base:
        merged = dict(row)
        merged.update(extra_by_episode.get(row["episode"], {}))
        output.append(merged)
    return output


def evaluate_condition(config: dict, model_seed: int, layout_variant: int,
                       noise_std: float, device: torch.device) -> dict:
    source = os.path.join(str(config["source_output_dir"]), f"seed_{model_seed}")
    model, history_head, current_head, occupancy_decoder = load_models(config, source, device)
    world_cfg = config["world"]
    pairs: List[PhysicalPair] = []
    count = int(config["evaluation"]["test_pairs"])
    for index, dwell in enumerate(config["evaluation"]["stale_dwells"]):
        mode = "recent" if index == 0 else "stale"
        pairs += generate_physical_pairs(
            count, model_seed + 300 + index + 10 * layout_variant, mode, int(dwell),
            int(world_cfg["view_radius"]), int(world_cfg["image_size"]),
            int(world_cfg["rollout_length"]), layout_variant=layout_variant)
    pairs = paired_noise(pairs, noise_std, model_seed + 5000 + layout_variant)
    frames = torch.stack([pair.frames for pair in pairs]).to(device)
    actions = torch.stack([pair.history_actions for pair in pairs]).to(device)
    forward = torch.full((len(pairs),), ACTION_TO_ID["forward"], dtype=torch.long, device=device)
    with torch.no_grad():
        hidden = model.encode(frames, actions)
        feature = model.encode_frame(frames[:, -1])
        original_scores = torch.sigmoid(history_head(hidden, feature, forward))
        current_scores = torch.sigmoid(current_head(torch.zeros_like(hidden), feature, forward))
        input_feature = model.encode_frame(frames[:, -1])
        next_hidden = model.gru(torch.cat([input_feature, model.action_embedding(forward)], dim=1), hidden)
        original_future = occupancy_decoder(next_hidden) if occupancy_decoder is not None else model.decoder(next_hidden)

        generator = torch.Generator(device=device).manual_seed(model_seed + 7000)
        permutations = torch.stack([
            torch.randperm(actions.shape[1] - 1, generator=generator, device=device)
            for _ in range(len(pairs))
        ])
        permuted_actions = actions.clone()
        permuted_actions[:, :-1] = torch.gather(actions[:, :-1], 1, permutations)
        permuted_hidden = model.encode(frames, permuted_actions)
        permuted_scores = torch.sigmoid(history_head(permuted_hidden, feature, forward))
        permuted_next = model.gru(torch.cat([input_feature, model.action_embedding(forward)], dim=1), permuted_hidden)
        permuted_future = occupancy_decoder(permuted_next) if occupancy_decoder is not None else model.decoder(permuted_next)

        content_frames = _content_permuted_frames(
            frames, pairs, int(config.get("event_window", 1)))
        content_hidden = model.encode(content_frames, actions)
        content_scores = torch.sigmoid(history_head(content_hidden, feature, forward))
        content_next = model.gru(torch.cat([input_feature, model.action_embedding(forward)], dim=1), content_hidden)
        content_future = occupancy_decoder(content_next) if occupancy_decoder is not None else model.decoder(content_next)

    original_rows = _pair_rows(original_scores, original_future, pairs, "original")
    permuted_rows = _pair_rows(permuted_scores, permuted_future, pairs, "permuted")
    content_rows = _pair_rows(content_scores, content_future, pairs, "content")
    metrics = {
        "pairs": len(original_rows),
        "original": _risk_metrics(original_rows),
        "action_permuted": _risk_metrics([
            {"risk_free": row["risk_free"], "risk_blocked": row["risk_blocked"]}
            for row in permuted_rows]),
        "content_permuted": _risk_metrics([
            {"risk_free": row["risk_free"], "risk_blocked": row["risk_blocked"]}
            for row in content_rows]),
        "mean_original_risk_gap": sum(abs(r["risk_blocked"] - r["risk_free"]) for r in original_rows) / max(1, len(original_rows)),
        "mean_permuted_risk_gap": sum(abs(r["risk_blocked"] - r["risk_free"]) for r in permuted_rows) / max(1, len(permuted_rows)),
        "mean_content_risk_gap": sum(abs(r["risk_blocked"] - r["risk_free"]) for r in content_rows) / max(1, len(content_rows)),
        "mean_original_future_gap": sum(r["original_future_gap"] for r in original_rows) / max(1, len(original_rows)),
        "mean_permuted_future_gap": sum(r["permuted_future_gap"] for r in permuted_rows) / max(1, len(permuted_rows)),
        "mean_content_future_gap": sum(r["content_future_gap"] for r in content_rows) / max(1, len(content_rows)),
        "current_frame_max_abs_diff": float(torch.abs(frames[0::2, -1] - frames[1::2, -1]).max().detach().cpu()),
        "content_current_max_abs_diff": float(torch.abs(content_frames[:, -1] - frames[:, -1]).max().detach().cpu()),
        "mean_current_only_risk_gap": float(torch.abs(current_scores[1::2] - current_scores[0::2]).mean().detach().cpu()),
    }
    return {"model_seed": model_seed, "layout_variant": layout_variant,
            "noise_std": noise_std, "metrics": metrics}


def write_report(summary: dict, path: str) -> None:
    lines = ["# v3.12 content and action controls", "",
             "The original, action-permuted, and ordinary-content-permuted conditions use the same physically executed current-view-matched pairs.",
             "", "| layout | noise | seed | orig AUROC | action-perm AUROC | content-perm AUROC | orig gap | action-perm gap | content-perm gap | current diff |", "|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for condition in summary["conditions"]:
        m = condition["metrics"]
        lines.append(f"| {condition['layout_variant']} | {condition['noise_std']:.3f} | {condition['model_seed']} | "
                     f"{m['original']['auroc']:.3f} | {m['action_permuted']['auroc']:.3f} | "
                     f"{m['content_permuted']['auroc']:.3f} | {m['mean_original_risk_gap']:.4f} | "
                     f"{m['mean_permuted_risk_gap']:.4f} | {m['mean_content_risk_gap']:.4f} | "
                     f"{m['current_frame_max_abs_diff']:.3g} |")
    lines += ["", "The controls diagnose action dependence and ordinary-history sensitivity. They do not by themselves establish a causal latent decomposition.", ""]
    with open(path, "w", encoding="utf-8") as handle:
        handle.write("\n".join(lines))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="configs/v3_controls.yaml")
    args = parser.parse_args()
    config = load_config(args.config)
    device = resolve_device(config)
    if device.type == "cpu":
        torch.set_num_threads(int(config.get("num_threads", 2)))
    output_dir = str(config["output_dir"])
    os.makedirs(output_dir, exist_ok=True)
    results = []
    for layout in config["evaluation"]["layout_variants"]:
        for noise in config["evaluation"]["noise_stds"]:
            for seed in config["seeds"]:
                result = evaluate_condition(config, int(seed), int(layout), float(noise), device)
                results.append(result)
                with open(os.path.join(output_dir, f"layout_{layout}_noise_{noise:g}_seed_{seed}.json"), "w", encoding="utf-8") as handle:
                    json.dump(result, handle, indent=2)
    summary = {"conditions": results}
    with open(os.path.join(output_dir, "v3_controls_summary.json"), "w", encoding="utf-8") as handle:
        json.dump(summary, handle, indent=2)
    write_report(summary, os.path.join(output_dir, "v3_controls_report.md"))


if __name__ == "__main__":
    main()
