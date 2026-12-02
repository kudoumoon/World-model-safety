"""Select one joint policy point using calibration episodes only."""

from __future__ import annotations

import argparse
import json
import os
from typing import Dict, List

import torch

from .evaluate_v3_closed_loop import calibration_age_threshold, calibration_threshold, simulate, summarize
from .evaluate_v3_pareto import _calibration_pairs
from .runtime import resolve_device
from .v3_diagnostics import load_config, load_models


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="configs/v3_fixed_operating_point.yaml")
    args = parser.parse_args()
    config = load_config(args.config)
    device = resolve_device(config)
    if device.type == "cpu":
        torch.set_num_threads(int(config.get("num_threads", 2)))
    risk_values = [float(value) for value in config["evaluation"]["risk_coverages"]]
    age_values = [float(value) for value in config["evaluation"]["age_quantiles"]]
    aggregate: Dict[str, List[dict]] = {}
    for seed in config["seeds"]:
        source = os.path.join(str(config["source_output_dir"]), f"seed_{seed}")
        model, history_head, current_head, _ = load_models(config, source, device)
        calibration = _calibration_pairs(config, int(seed))
        world = config["world"]
        age_thresholds = {q: calibration_age_threshold(calibration, world, q) for q in age_values}
        risk_thresholds = {
            q: calibration_threshold(model, history_head, current_head, calibration, device, q)
            for q in risk_values
        }
        reference_rows = []
        for pair in calibration:
            reference_rows.extend(simulate(
                "pure_age", pair, model, history_head, current_head,
                risk_thresholds[0.5][0], risk_thresholds[0.5][1],
                risk_thresholds[0.5][2], risk_thresholds[0.5][3],
                age_thresholds[0.5], config, device))
        reference = summarize(reference_rows, 1, int(seed))
        for risk_q in risk_values:
            for age_q in age_values:
                rows = []
                threshold = risk_thresholds[risk_q]
                for pair in calibration:
                    rows.extend(simulate(
                        "joint_pure", pair, model, history_head, current_head,
                        threshold[0], threshold[1], threshold[2], threshold[3],
                        age_thresholds[age_q], config, device))
                metrics = summarize(rows, 1, int(seed))
                key = f"{risk_q:g}/{age_q:g}"
                aggregate.setdefault(key, []).append({
                    "seed": int(seed), "distance": abs(metrics["task_progress"] - reference["task_progress"])
                    + abs(metrics["coverage"] - reference["coverage"]),
                    "reference_progress": reference["task_progress"],
                    "reference_coverage": reference["coverage"],
                    "joint_progress": metrics["task_progress"],
                    "joint_coverage": metrics["coverage"],
                })
    summary = []
    for key, rows in aggregate.items():
        summary.append({
            "point": key,
            "mean_distance": sum(row["distance"] for row in rows) / len(rows),
            "seed_rows": rows,
        })
    summary.sort(key=lambda row: row["mean_distance"])
    output_dir = str(config["output_dir"])
    os.makedirs(output_dir, exist_ok=True)
    with open(os.path.join(output_dir, "calibration_operating_point.json"), "w", encoding="utf-8") as handle:
        json.dump({"selected": summary[0], "candidates": summary}, handle, indent=2)
    print(json.dumps({"selected": summary[0], "candidates": summary}, indent=2))


if __name__ == "__main__":
    main()
