"""Compare risk-only, age-only, and joint policies on matched operating points."""

from __future__ import annotations

import argparse
import json
import os
from collections import defaultdict
from typing import Dict, List

from .evaluate_v3_closed_loop import (calibration_age_threshold,
                                      calibration_threshold, paired_noise,
                                      simulate, summarize)
from .physical_dataset import generate_physical_pairs
from .runtime import resolve_device
from .v3_diagnostics import load_config, load_models
import torch


def _calibration_pairs(config: dict, seed: int):
    world = config["world"]
    pairs = []
    for index, dwell in enumerate(config["evaluation"]["calibration_dwells"]):
        mode = "recent" if index == 0 else "stale"
        pairs.extend(generate_physical_pairs(
            int(config["evaluation"]["calibration_pairs"]), seed + 800 + index,
            mode, int(dwell), int(world["view_radius"]), int(world["image_size"]),
            int(world["rollout_length"]), layout_variant=0))
    return pairs


def evaluate(config: dict) -> dict:
    device = resolve_device(config)
    if device.type == "cpu":
        torch.set_num_threads(int(config.get("num_threads", 2)))
    output_dir = str(config["output_dir"])
    os.makedirs(output_dir, exist_ok=True)
    risk_coverages = [float(v) for v in config["evaluation"]["risk_coverages"]]
    age_quantiles = [float(v) for v in config["evaluation"]["age_quantiles"]]
    policies: Dict[str, List[dict]] = defaultdict(list)
    for model_seed in config["seeds"]:
        source = os.path.join(str(config["source_output_dir"]), f"seed_{model_seed}")
        model, history_head, current_head, _ = load_models(config, source, device)
        calibration = _calibration_pairs(config, int(model_seed))
        world = config["world"]
        age_thresholds = {
            q: calibration_age_threshold(calibration, world, q) for q in age_quantiles
        }
        risk_thresholds = {}
        for q in risk_coverages:
            risk_thresholds[q] = calibration_threshold(
                model, history_head, current_head, calibration, device, q)
        for layout in config["evaluation"]["layout_variants"]:
            pairs = []
            for index, dwell in enumerate(config["evaluation"]["stale_dwells"]):
                mode = "recent" if index == 0 else "stale"
                pairs += generate_physical_pairs(
                    int(config["evaluation"]["test_pairs"]), int(model_seed) + 300 + index,
                    mode, int(dwell), int(world["view_radius"]), int(world["image_size"]),
                    int(world["rollout_length"]), layout_variant=int(layout))
            for noise in config["evaluation"]["noise_stds"]:
                noisy_pairs = paired_noise(pairs, float(noise), int(model_seed) + 5000)
                condition = f"layout_{layout}_noise_{float(noise):g}"
                for q, threshold_info in risk_thresholds.items():
                    history_threshold, current_threshold, history_tie, current_tie = threshold_info
                    rows = []
                    for pair in noisy_pairs:
                        rows.extend(simulate(
                            "pure_risk", pair, model, history_head, current_head,
                            history_threshold, current_threshold, history_tie, current_tie,
                            float("inf"), config, device))
                    policies[f"{condition}/risk_only/q{q:g}"] .append({
                        "seed": int(model_seed), "coverage_target": q,
                        "age_quantile": None, "metrics": summarize(
                            rows, int(config["evaluation"]["bootstrap_samples"]), int(model_seed))})
                for q, age_threshold in age_thresholds.items():
                    rows = []
                    for pair in noisy_pairs:
                        rows.extend(simulate(
                            "pure_age", pair, model, history_head, current_head,
                            risk_thresholds[0.5][0], risk_thresholds[0.5][1],
                            risk_thresholds[0.5][2], risk_thresholds[0.5][3],
                            age_threshold, config, device))
                    policies[f"{condition}/pure_age/q{q:g}"].append({
                        "seed": int(model_seed), "coverage_target": None,
                        "age_quantile": q, "metrics": summarize(
                            rows, int(config["evaluation"]["bootstrap_samples"]), int(model_seed))})
                rows = []
                for pair in noisy_pairs:
                    rows.extend(simulate(
                        "pure_support", pair, model, history_head, current_head,
                        risk_thresholds[0.5][0], risk_thresholds[0.5][1],
                        risk_thresholds[0.5][2], risk_thresholds[0.5][3],
                        float("inf"), config, device))
                policies[f"{condition}/support_only"].append({
                    "seed": int(model_seed), "coverage_target": None,
                    "age_quantile": None, "metrics": summarize(
                        rows, int(config["evaluation"]["bootstrap_samples"]), int(model_seed))})
                for risk_q, threshold_info in risk_thresholds.items():
                    for age_q, age_threshold in age_thresholds.items():
                        history_threshold, current_threshold, history_tie, current_tie = threshold_info
                        rows = []
                        for pair in noisy_pairs:
                            rows.extend(simulate(
                                "joint_pure", pair, model, history_head, current_head,
                                history_threshold, current_threshold, history_tie, current_tie,
                                age_threshold, config, device))
                        policies[f"{condition}/joint_pure/q{risk_q:g}/age{age_q:g}"].append({
                            "seed": int(model_seed), "coverage_target": risk_q,
                            "age_quantile": age_q, "metrics": summarize(
                                rows, int(config["evaluation"]["bootstrap_samples"]), int(model_seed))})
    result = {"policies": policies}
    serializable = {"policies": dict(policies)}
    with open(os.path.join(output_dir, "v3_pareto_metrics.json"), "w", encoding="utf-8") as handle:
        json.dump(serializable, handle, indent=2)
    write_report(serializable, os.path.join(output_dir, "v3_pareto_report.md"))
    return serializable


def write_report(result: dict, path: str) -> None:
    lines = ["# v3.15 orthogonal safety policy comparison", "",
             "All policies use the same physically executed pairs. pure_risk uses hidden risk to forward or stop, pure_age uses only evidence age to forward or stop, support_only uses only observation-derived support to forward or stop, and joint_pure requires both age and hidden risk and stops otherwise.",
             "", "| policy | seed | target risk coverage | age quantile | collision | progress | coverage | abstention | collision/progress | cluster CI |", "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for key, entries in result["policies"].items():
        for entry in entries:
            m = entry["metrics"]
            ci = m["collision_cluster_bootstrap_95"]
            lines.append(f"| {key} | {entry['seed']} | {entry['coverage_target']} | {entry['age_quantile']} | "
                         f"{m['collision_rate']:.3f} | {m['task_progress']:.3f} | {m['coverage']:.3f} | "
                         f"{m['abstention_rate']:.3f} | {m['collision_per_progress']:.3f} | [{ci[0]:.3f}, {ci[1]:.3f}] |")
    lines += ["", "The table is an empirical Pareto surface. Matching coverage or progress must be done across rows with the same layout, noise, and seed.", ""]
    with open(path, "w", encoding="utf-8") as handle:
        handle.write("\n".join(lines))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="configs/v3_pareto.yaml")
    args = parser.parse_args()
    evaluate(load_config(args.config))


if __name__ == "__main__":
    main()
