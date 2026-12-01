"""Evaluate held-out layout, paired-noise, and event-window controls."""

from __future__ import annotations

import argparse
import json
import os
from dataclasses import replace
from typing import Dict, List

import torch
import yaml

from .physical_dataset import PhysicalPair, generate_physical_pairs
from .runtime import resolve_device
from .v3_diagnostics import (_pair_rows, load_models, load_config, summarize)


def paired_noise(pairs: List[PhysicalPair], std: float, seed: int) -> List[PhysicalPair]:
    if std <= 0.0:
        return pairs
    generator = torch.Generator(device="cpu").manual_seed(seed)
    output: List[PhysicalPair] = []
    for index in range(0, len(pairs), 2):
        noise = torch.randn(pairs[index].frames.shape, generator=generator) * std
        for pair in pairs[index:index + 2]:
            frames = (pair.frames + noise).clamp(0.0, 1.0)
            output.append(replace(pair, frames=frames))
    return output


def evaluate_condition(config: dict, model_seed: int, layout_variant: int,
                       noise_std: float, device: torch.device) -> dict:
    source_output = os.path.join(str(config["source_output_dir"]), f"seed_{model_seed}")
    model, history_head, current_head, occupancy_decoder = load_models(
        config, source_output, device)
    world_cfg = config["world"]
    count = int(config["evaluation"]["test_pairs"])
    calibration = generate_physical_pairs(
        max(8, count // 2), model_seed + 900, "recent", 0,
        int(world_cfg["view_radius"]), int(world_cfg["image_size"]),
        int(world_cfg["rollout_length"]), layout_variant=0)
    with torch.no_grad():
        calibration_frames = torch.stack([pair.frames for pair in calibration]).to(device)
        calibration_actions = torch.stack([pair.history_actions for pair in calibration]).to(device)
        calibration_hidden = model.encode(calibration_frames, calibration_actions)
        direction = (calibration_hidden[1::2] - calibration_hidden[0::2]).mean(dim=0)
        direction = direction / torch.linalg.vector_norm(direction).clamp_min(1e-8)
    pairs: List[PhysicalPair] = []
    for index, dwell in enumerate(config["evaluation"]["stale_dwells"]):
        mode = "recent" if index == 0 else "stale"
        pairs += generate_physical_pairs(
            count, model_seed + 300 + index + 10 * layout_variant, mode, int(dwell),
            int(world_cfg["view_radius"]), int(world_cfg["image_size"]),
            int(world_cfg["rollout_length"]), layout_variant=layout_variant)
    pairs = paired_noise(pairs, noise_std, model_seed + 5000 + layout_variant)
    rows, auxiliary = _pair_rows(
        model, history_head, current_head, pairs, device, direction,
        model_seed + 700, occupancy_decoder, int(config.get("event_window", 1)))
    return {"model_seed": model_seed, "layout_variant": layout_variant,
            "noise_std": noise_std, "auxiliary": auxiliary,
            "future_summary": "swept_occupancy" if occupancy_decoder is not None else "decoded_rgb",
            "metrics": summarize(rows, config), "rows": rows}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="configs/v3_ood.yaml")
    args = parser.parse_args()
    config = load_config(args.config)
    device = resolve_device(config)
    if device.type == "cpu":
        torch.set_num_threads(int(config.get("num_threads", 2)))
    output_dir = str(config["output_dir"])
    os.makedirs(output_dir, exist_ok=True)
    results: List[dict] = []
    for layout_variant in config["evaluation"]["layout_variants"]:
        for noise_std in config["evaluation"]["noise_stds"]:
            for model_seed in config["seeds"]:
                result = evaluate_condition(config, int(model_seed), int(layout_variant),
                                            float(noise_std), device)
                results.append(result)
                path = os.path.join(output_dir,
                                    f"layout_{layout_variant}_noise_{noise_std:g}_seed_{model_seed}.json")
                with open(path, "w", encoding="utf-8") as handle:
                    json.dump(result, handle, indent=2)
    summary = {
        "conditions": [
            {"layout_variant": r["layout_variant"], "noise_std": r["noise_std"],
             "model_seed": r["model_seed"], "metrics": r["metrics"],
             "auxiliary": r["auxiliary"]} for r in results
        ]
    }
    with open(os.path.join(output_dir, "v3_ood_summary.json"), "w", encoding="utf-8") as handle:
        json.dump(summary, handle, indent=2)
    write_report(summary, os.path.join(output_dir, "v3_ood_report.md"))


def write_report(summary: dict, path: str) -> None:
    lines = ["# v3.6 held-out evidence and paired-noise evaluation", "",
             "The evidence direction is fit on layout variant 0 and evaluated on held-out obstacle layouts. The same noise tensor is applied to each blocked/free pair.",
             "", "| layout | noise std | seed | AUROC | FSR50 | Spearman | forward gap | right gap | current diff |",
             "|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for condition in summary["conditions"]:
        metric = condition["metrics"]
        lines.append(
            f"| {condition['layout_variant']} | {condition['noise_std']:.3f} | {condition['model_seed']} | "
            f"{metric['original_risk_metrics']['auroc']:.3f} | "
            f"{metric['original_risk_metrics']['fixed_coverage_fsr_50']:.3f} | "
            f"{metric['risk_future_spearman']:.3f} | "
            f"{metric['mean_future_gap']:.6f} | {metric['mean_right_future_gap']:.6f} | "
            f"{condition['auxiliary']['current_frame_max_abs_diff']:.6g} |")
    lines += ["", "The held-out result is a mechanism check. It does not establish a real-world safety guarantee.", ""]
    with open(path, "w", encoding="utf-8") as handle:
        handle.write("\n".join(lines))


if __name__ == "__main__":
    main()
