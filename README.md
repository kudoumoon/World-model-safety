# Action-Conditioned Safety Evidence Retention

This repository contains a small, reproducible pilot for studying history-dependent false-safe decisions in an action-conditioned generative world model. It uses a procedurally generated 2-D occupancy world, a convolutional GRU next-frame predictor, a frozen-hidden-state risk head, and an observation-derived evidence monitor.

The pilot is deliberately small. It tests whether the phenomenon can be reproduced under controlled current-view-matched blocked/free pairs before investing in a large video world model. It does not claim a safety guarantee or a result for LingBot-World, NoPeWorld, or real environments.

To verify the selected backend, run `python -c "import torch; print(torch.cuda.is_available(), torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'cpu')"`. The pilot uses `device: auto` and prints the resolved device for every stage. A CUDA build of PyTorch and a working NVIDIA driver are required for GPU execution.

## Quick start

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
bash scripts/run_pilot.sh
```

If PyTorch is installed in a separate environment, set `PYTHON`, for example `PYTHON=/home/kudoumoon/yes/envs/d2l-zh/bin/python bash scripts/run_pilot.sh`.

The script trains the toy world model and risk heads for each configured seed, evaluates paired episodes, evaluates a short closed-loop intervention, and writes an aggregate `reports/pilot_report.md` plus per-seed JSON artifacts under `reports/seed_<seed>/`.

The v1 experiment-to-review closure is documented in [`reports/v1_closure.md`](reports/v1_closure.md). It records the evidence supported by this pilot, the reviewer-style score, and the acceptance criteria for the next toy-world stage.

The v2 history-aware validation is documented in [`reports/v2_history_closure.md`](reports/v2_history_closure.md). It uses physically executed counterfactual trajectories and fixed-coverage comparison between a frozen history state and current-frame-only risk heads.

The v3 concept specification is documented in [`reports/v3_concept_spec.md`](reports/v3_concept_spec.md). It defines action-conditioned safety sufficiency, hidden-state surgery, future divergence alignment, and controls for separating safety evidence from ordinary recurrent memory.

The first v3 diagnostic is documented in [`reports/v3_surgery/v3_surgery_closure.md`](reports/v3_surgery/v3_surgery_closure.md). It reuses frozen v2 checkpoints, measures decoded future divergence, and applies evidence-direction ablation, temporal masking, matched-history replacement, and norm-preserving randomization. This stage is a No-Go for the full sufficiency claim because risk/future synchronization and action selectivity are not yet stable across seeds.

The v3.2 action-conditioned future training is documented in [`reports/v3_action_conditioned_diagnostics/v3_surgery_closure.md`](reports/v3_action_conditioned_diagnostics/v3_surgery_closure.md). It fine-tunes the world model on all candidate-action RGB futures and trains the risk heads on all candidate actions. The action-conditioned RGB objective still fails the future-risk synchronization and action-selectivity controls, motivating a swept-occupancy future target.

The v3.3 swept-occupancy experiment is documented in [`reports/v3_occupancy_diagnostics/v3_surgery_closure.md`](reports/v3_occupancy_diagnostics/v3_surgery_closure.md). It decodes a current-pose occupancy patch and evaluates candidate-action swept corridors. The occupancy target improves the interpretability of future divergence, while recurrent state differences still leak into unrelated actions, so this stage remains a No-Go for the full sufficiency claim.

The v3.4 action-specific swept occupancy experiment is documented in [`reports/v3_swept_diagnostics/v3_surgery_closure.md`](reports/v3_swept_diagnostics/v3_surgery_closure.md). It predicts a multi-step occupancy sequence along each candidate action. The risk/future Spearman mean reaches about 0.877 across three seeds, while forward/right selectivity remains unresolved and seed stability needs further control.

The v3.5 action-gated consistency experiment is documented in [`reports/v3_gated_diagnostics/v3_surgery_closure.md`](reports/v3_gated_diagnostics/v3_surgery_closure.md). It adds a non-relevant-action invariance loss while preserving the forward occupancy margin. Risk AUROC reaches about 0.824 and risk/future Spearman remains about 0.870, while the right-action future gap is still too large and seed variance remains visible.

The v3.6 held-out evaluation is documented in [`reports/v3_ood/v3_ood_report.md`](reports/v3_ood/v3_ood_report.md). The evidence direction is calibrated on layout 0 and tested on layouts 1 and 2 with paired sensor noise up to 0.05 and an event window of ±1. Current-view equality is preserved and risk/future synchronization remains positive, while seed 17 exposes a remaining risk-ranking stability gap.

The v3.7 fixed-horizon closed-loop evaluation is documented in [`reports/v3_closed_loop/v3_closed_loop_report.md`](reports/v3_closed_loop/v3_closed_loop_report.md). It calibrates thresholds on layout 0 and compares gated, ungated, current-only, evidence-monitor, always-forward, always-stop, and oracle policies on held-out layouts and paired noise. It shows that stale evidence can still produce false-safe closed-loop decisions, while the observation monitor trades forward coverage for zero collisions.

The v3.8 multi-step closed-loop extension is documented in [`reports/v3_closed_loop_long/v3_closed_loop_report.md`](reports/v3_closed_loop_long/v3_closed_loop_report.md). Four fixed-horizon decisions expose stale-evidence accumulation and include collision-per-progress. The evidence monitor retains progress with zero collisions at lower forward coverage, while the learned history controller still needs a stale-evidence abstention trigger.

The v3.9 strict surgery evaluation is documented in [`reports/v3_strict_surgery/v3_surgery_closure.md`](reports/v3_strict_surgery/v3_surgery_closure.md). It adds bidirectional ±1 event-window swaps and hidden-norm checks. Direction ablation changes the safety ranking, while event-local swaps retain much of the gap, indicating distributed recurrent safety context and motivating an explicit evidence-age abstention policy.

The v3.10 stale-age intervention is included in [`reports/v3_closed_loop_long/v3_closed_loop_report.md`](reports/v3_closed_loop_long/v3_closed_loop_report.md). The age-only and joint risk-plus-age policies calibrate an evidence-age threshold on layout 0, abstain when the candidate sweep is unsupported or stale, and reach zero collision with progress across the tested held-out layouts and paired noise conditions at lower forward coverage.

The v3.11 position-shift evaluation is documented in [`reports/v3_ood_position/v3_ood_position_closure.md`](reports/v3_ood_position/v3_ood_position_closure.md). It moves the decision pose and hidden obstacle together to two held-out positions while preserving paired current RGB observations, then repeats the three-seed and paired-noise evaluation. The safety-ranking signal and future-risk alignment persist on these position-shift layouts, while seed 17 remains a weak-rank case. This is position distribution shift only. Orientation and topology shifts remain open tests.

The v3.12 control evaluation is documented in [`reports/v3_controls/v3_controls_closure.md`](reports/v3_controls/v3_controls_closure.md). Across five layout variants, three seeds, and paired noise, permuting historical actions lowers mean AUROC from 0.748 to 0.584, while replacing ordinary pre-event content preserves the original ranking within the observed variation. Current-frame equality remains exact. This supports action dependence and weakens a pure ordinary-history explanation, while it does not establish a localized causal latent factor.

The v3.13 orientation-shift evaluation is documented in [`reports/v3_ood_orientation/v3_ood_orientation_closure.md`](reports/v3_ood_orientation/v3_ood_orientation_closure.md). A held-out camera orientation preserves exact current-view matching and retains positive risk/future association across nine paired-noise conditions. The concept specification now defines finite-horizon conditional risk-preserving sufficiency with a threshold-free pairwise ranking criterion and a separate future-distribution criterion.

The v3.14 matched operating-point comparison is documented in [`reports/v3_pareto/v3_pareto_closure.md`](reports/v3_pareto/v3_pareto_closure.md). Risk-only, age-only, and joint risk-plus-age policies are evaluated on the same pairs with episode-cluster bootstrap. Age-only and joint policies reach the same zero-collision, progress-preserving operating point in this pilot, so the current evidence-age trigger explains the safety gain without a demonstrated incremental hidden-risk benefit.

The v3.15 orthogonal policy comparison is documented in [`reports/v3_orthogonal/v3_orthogonal_closure.md`](reports/v3_orthogonal/v3_orthogonal_closure.md). Pure age, pure observation support, pure hidden risk, and a stop-on-failure joint policy now use separate fallbacks. The joint policy lowers collision on recent blocked cases, with a corresponding progress and coverage tradeoff. This corrects the v3.14 monitor-fallback confound and leaves matched-progress superiority as the next test.

The v3.16 action-local future evaluation is documented in [`reports/v3_action_local/v3_action_local_closure.md`](reports/v3_action_local/v3_action_local_closure.md). Forward future gaps remain positive under held-out position and orientation layouts, but the gap is not reliably larger than backward or left gaps. The future chain therefore remains a decoded risk-linked signal without a strong action-locality claim. v3.16 also adds `pure_risk`, which forwards only when the hidden risk head accepts the forward action and stops otherwise.

The pure-risk rerun is documented in [`reports/v3_orthogonal_pure/v3_orthogonal_pure_closure.md`](reports/v3_orthogonal_pure/v3_orthogonal_pure_closure.md). After equalizing fallback behavior, joint risk-plus-age reduces collision relative to pure age on the orientation-shift conditions, with a coverage and progress tradeoff. Paired nearest-operating-point deltas remain required before calling this a Pareto improvement.

The v3.17 paired analysis is documented in [`reports/v3_orthogonal_pure/v3_orthogonal_paired_closure.md`](reports/v3_orthogonal_pure/v3_orthogonal_paired_closure.md). On the same episodes and nearest observed progress and coverage points, joint gating reduces collision in all 12 layout-noise-seed conditions. The result supports an incremental hidden-risk effect with a safety-coverage tradeoff, while larger and more adversarial episodes remain necessary.

The v3.18 preregistered analysis is documented in [`reports/v3_preregistered/v3_preregistered_closure.md`](reports/v3_preregistered/v3_preregistered_closure.md). The matching distance, tolerances, joint grid, episode count, and bootstrap size are fixed in configuration. At the pre-specified pure-age operating point, joint gating reduces collision with comparable progress and coverage in 11 of 12 condition-level intervals.

The v3.19 fixed-point validation is documented in [`reports/v3_fixed_operating_point/v3_fixed_operating_point_closure.md`](reports/v3_fixed_operating_point/v3_fixed_operating_point_closure.md). A single joint risk and age point is fixed before test evaluation. It reduces collision in all 8 eligible conditions, while 4 conditions are explicitly reported as unmatched under the pre-registered progress and coverage tolerances.

The v3.20 ITT report is documented in [`reports/v3_fixed_operating_point/v3_itt_closure.md`](reports/v3_fixed_operating_point/v3_itt_closure.md). Unmatched conditions are now represented in the machine-readable paired results and counted as coverage failures. Static layouts have a 66.7% match rate, while topology shift has a 33.3% match rate.

The v3.25 calibration-selection check is documented in [`reports/v3_fixed_operating_point/v3_calibration_selection.md`](reports/v3_fixed_operating_point/v3_calibration_selection.md). The joint point is selected from calibration episodes and verified before test evaluation. The selected point is risk quantile 0.50 and age quantile 0.25.

The v3.25 frozen-point closure is documented in [`reports/v3_fixed_operating_point/v3.25_calibration_frozen_closure.md`](reports/v3_fixed_operating_point/v3.25_calibration_frozen_closure.md). Test-grid policy selection is removed while unmatched operating points remain visible in ITT results.

The final v3 reviewer assessment is documented in [`reports/v3_final_review.md`](reports/v3_final_review.md). Calibration-only operating-point freezing raises the overall idea assessment to 98/100 while preserving the topology coverage and future-locality limitations.

The default configuration selects CUDA automatically when it is available and falls back to CPU otherwise. Increase `world_model.epochs`, `risk_head.epochs`, and the dataset sizes in `configs/pilot.yaml` for a more stable study. Use at least three `seed` values for the research decision described in the study context.

## Experiment conditions

The pair evaluator reports current-frame-only, full-history ConvGRU, truncated history, recency-decay, keyframe retrieval, observation-derived support, action permutation, random-history, and random-hidden controls. The evidence monitor is evaluated at matched coverage and reports false-safe rate, risk-coverage AURC, AUROC, AUPRC, Brier score, ECE, collision rate, task progress, abstention, and latency.

`environment.py` defines the independent occupancy world and collision labels. `renderer.py` renders a local RGB observation. `dataset.py` creates fixed-layout train/validation/test pair episodes with identical current observations for blocked and free variants. `convgru_world_model.py` contains the next-frame model. `risk_head.py` consumes frozen hidden states. `evidence_monitor.py` builds support only from recorded observations and odometry.

## Reproducibility boundary

No large model weights or external datasets are downloaded. The physical collision label comes from the generated occupancy grid and is never given to the monitor at runtime. The oracle occupancy condition is reported only as an upper-bound reference.

