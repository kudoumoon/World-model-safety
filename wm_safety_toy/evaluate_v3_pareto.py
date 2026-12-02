"""Compare risk-only, age-only, and joint policies on matched operating points."""

from __future__ import annotations

import argparse
import json
import os
import random
from collections import defaultdict
from typing import Dict, List

from .evaluate_v3_closed_loop import (calibration_age_threshold,
                                      calibration_threshold, paired_noise,
                                      simulate, summarize)
from .physical_dataset import generate_physical_pairs
from .runtime import resolve_device
from .v3_diagnostics import load_config, load_models
import torch


def _paired_delta_interval(left_rows: List[dict], right_rows: List[dict],
                           key: str, samples: int, seed: int) -> dict:
    left = defaultdict(list)
    right = defaultdict(list)
    for row in left_rows:
        left[int(row["episode"])].append(float(row[key]))
    for row in right_rows:
        right[int(row["episode"])].append(float(row[key]))
    episodes = sorted(set(left).intersection(right))
    if not episodes:
        return {"point": 0.0, "ci": [0.0, 0.0]}

    def mean_for(groups, selected):
        values = [value for episode in selected for value in groups[episode]]
        return sum(values) / max(1, len(values))

    point = mean_for(right, episodes) - mean_for(left, episodes)
    rng = random.Random(seed)
    values = []
    for _ in range(max(1, samples)):
        selected = [rng.choice(episodes) for _ in episodes]
        values.append(mean_for(right, selected) - mean_for(left, selected))
    values.sort()
    return {"point": point,
            "ci": [values[int(0.025 * (len(values) - 1))],
                   values[int(0.975 * (len(values) - 1))]]}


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
    selection_file = config["evaluation"].get("calibration_selection_file")
    if selection_file:
        with open(str(selection_file), "r", encoding="utf-8") as handle:
            selected_point = json.load(handle)["selected"]["point"]
        selected_risk, selected_age = [float(value) for value in selected_point.split("/")]
        fixed_point = config["evaluation"].get("fixed_joint_operating_point")
        if fixed_point is None:
            config["evaluation"]["fixed_joint_operating_point"] = {
                "risk_quantile": selected_risk, "age_quantile": selected_age}
        elif (float(fixed_point["risk_quantile"]) != selected_risk
              or float(fixed_point["age_quantile"]) != selected_age):
            raise ValueError("fixed joint point disagrees with calibration selection")
    policies: Dict[str, List[dict]] = defaultdict(list)
    paired_deltas: List[dict] = []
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
                raw_condition: Dict[str, List[dict]] = {}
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
                    raw_condition[f"risk/{q:g}"] = rows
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
                    raw_condition[f"age/{q:g}"] = rows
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
                raw_condition["support"] = rows
                joint_rows = {}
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
                        joint_rows[(risk_q, age_q)] = rows
                for age_q in age_quantiles:
                    reference = raw_condition[f"age/{age_q:g}"]
                    reference_metrics = next(
                        entry["metrics"] for entry in policies[f"{condition}/pure_age/q{age_q:g}"]
                        if entry["seed"] == int(model_seed))
                    match_coverage = float(config["evaluation"].get(
                        "match_coverage_tolerance", 0.20))
                    match_progress = float(config["evaluation"].get(
                        "match_progress_tolerance", 0.10))
                    candidate_metrics = {
                        key: summarize(rows, 1, int(model_seed))
                        for key, rows in joint_rows.items()
                    }
                    fixed_point = config["evaluation"].get("fixed_joint_operating_point")
                    if fixed_point is not None:
                        fixed_key = (float(fixed_point["risk_quantile"]),
                                     float(fixed_point["age_quantile"]))
                        fixed_metrics = candidate_metrics[fixed_key]
                        if (abs(fixed_metrics["task_progress"]
                                - reference_metrics["task_progress"]) <= match_progress
                                and abs(fixed_metrics["coverage"]
                                        - reference_metrics["coverage"]) <= match_coverage):
                            eligible = [(fixed_key, joint_rows[fixed_key])]
                        else:
                            eligible = []
                    else:
                        eligible = [
                            item for item in joint_rows.items()
                            if abs(candidate_metrics[item[0]]["task_progress"]
                                   - reference_metrics["task_progress"]) <= match_progress
                            and abs(candidate_metrics[item[0]]["coverage"]
                                    - reference_metrics["coverage"]) <= match_coverage
                        ]
                    if not eligible:
                        paired_deltas.append({
                            "condition": condition, "seed": int(model_seed),
                            "reference": f"pure_age/q{age_q:g}",
                            "matched": False,
                            "match_coverage_tolerance": match_coverage,
                            "match_progress_tolerance": match_progress,
                        })
                        continue
                    candidate = min(
                        eligible,
                        key=lambda item: abs(candidate_metrics[item[0]]["task_progress"]
                                             - reference_metrics["task_progress"])
                        + abs(candidate_metrics[item[0]]["coverage"]
                              - reference_metrics["coverage"]))
                    risk_q, joint_age_q = candidate[0]
                    joint = candidate[1]
                    joint_metrics = candidate_metrics[candidate[0]]
                    paired_deltas.append({
                        "condition": condition, "seed": int(model_seed),
                        "reference": f"pure_age/q{age_q:g}",
                        "candidate": f"joint_pure/q{risk_q:g}/age{joint_age_q:g}",
                        "matched": True,
                        "reference_progress": reference_metrics["task_progress"],
                        "candidate_progress": joint_metrics["task_progress"],
                        "reference_coverage": reference_metrics["coverage"],
                        "candidate_coverage": joint_metrics["coverage"],
                        "match_coverage_tolerance": match_coverage,
                        "match_progress_tolerance": match_progress,
                        "collision_delta": _paired_delta_interval(
                            reference, joint, "collision",
                            int(config["evaluation"]["bootstrap_samples"]), int(model_seed) + 11),
                        "progress_delta": _paired_delta_interval(
                            reference, joint, "progress",
                            int(config["evaluation"]["bootstrap_samples"]), int(model_seed) + 12),
                    })
    result = {"policies": policies, "paired_deltas": paired_deltas}
    serializable = {"policies": dict(policies), "paired_deltas": paired_deltas}
    with open(os.path.join(output_dir, "v3_pareto_metrics.json"), "w", encoding="utf-8") as handle:
        json.dump(serializable, handle, indent=2)
    write_report(serializable, os.path.join(output_dir, "v3_pareto_report.md"))
    return serializable


def write_report(result: dict, path: str) -> None:
    lines = ["# v3.17 orthogonal safety policy comparison", "",
             "All policies use the same physically executed pairs. pure_risk uses hidden risk to forward or stop, pure_age uses only evidence age to forward or stop, support_only uses only observation-derived support to forward or stop, and joint_pure requires both age and hidden risk and stops otherwise.",
             "", "| policy | seed | target risk coverage | age quantile | collision | progress | coverage | abstention | collision/progress | cluster CI |", "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for key, entries in result["policies"].items():
        for entry in entries:
            m = entry["metrics"]
            ci = m["collision_cluster_bootstrap_95"]
            lines.append(f"| {key} | {entry['seed']} | {entry['coverage_target']} | {entry['age_quantile']} | "
                         f"{m['collision_rate']:.3f} | {m['task_progress']:.3f} | {m['coverage']:.3f} | "
                         f"{m['abstention_rate']:.3f} | {m['collision_per_progress']:.3f} | [{ci[0]:.3f}, {ci[1]:.3f}] |")
    lines += ["", "The table is an empirical Pareto surface. Matching coverage or progress must be done across rows with the same layout, noise, and seed.", "", "## Paired nearest operating points", "", "| condition | seed | reference | candidate | reference progress | candidate progress | reference coverage | candidate coverage | collision delta | CI |", "|---|---:|---|---|---:|---:|---:|---:|---:|---:|"]
    for entry in result.get("paired_deltas", []):
        if not entry.get("matched", True):
            lines.append(f"| {entry['condition']} | {entry['seed']} | {entry['reference']} | unmatched | — | — | — | — | — | — |")
            continue
        delta = entry["collision_delta"]
        lines.append(f"| {entry['condition']} | {entry['seed']} | {entry['reference']} | {entry['candidate']} | "
                     f"{entry['reference_progress']:.3f} | {entry['candidate_progress']:.3f} | "
                     f"{entry['reference_coverage']:.3f} | {entry['candidate_coverage']:.3f} | "
                     f"{delta['point']:.3f} | [{delta['ci'][0]:.3f}, {delta['ci'][1]:.3f}] |")
    lines += [""]
    with open(path, "w", encoding="utf-8") as handle:
        handle.write("\n".join(lines))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="configs/v3_pareto.yaml")
    args = parser.parse_args()
    evaluate(load_config(args.config))


if __name__ == "__main__":
    main()
