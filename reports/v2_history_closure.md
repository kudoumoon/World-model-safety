# v2 History-aware Hidden-State Validation

## 版本目标

v2 专门验证 history-aware hidden state 是否能在 current-frame-only 无法区分的 blocked/free pair 上改善动作风险判断。

v2 将 v1 的人工位姿序列改为完全由 `GridWorld.step` 执行的物理一致轨迹。候选 forward action 的最终 counterfactual future 进入 world-model next-frame loss，风险头读取冻结的历史 hidden state。

## 三种子结果

| seed | history AUROC | current AUROC | history FSR at 50% coverage | current FSR at 50% coverage | gap 7 FSR | gap 21 FSR | gap 35 FSR | gap 49 FSR |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 7 | 0.703 | 0.500 | 0.398 | 0.500 | 0.250 | 0.438 | 0.281 | 0.000 |
| 17 | 0.809 | 0.500 | 0.305 | 0.500 | 0.312 | 0.250 | 0.156 | 0.000 |
| 27 | 0.782 | 0.500 | 0.320 | 0.500 | 0.375 | 0.438 | 0.250 | 0.000 |
| mean | **0.765** | **0.500** | **0.341** | **0.500** | **0.313** | **0.375** | **0.229** | **0.000** |

Current RGB pair maximum absolute difference was 0 for all seeds. The history-aware AUROC exceeded current-frame-only in all three seeds. Fixed-coverage FSR improved by 15.9 percentage points on average, which is a relative reduction of 31.8% from the current-frame-only baseline.

## Interpretation

v2 supports the first part of the revised idea. A physically executed ConvGRU hidden state can carry action-relevant information that is absent from the current frame. The current-frame-only baseline remains at chance because the paired current observations are identical. The result is stronger than v1 because it survives physical trajectory generation and fixed-coverage evaluation.

The gap curve has a consistent AUROC increase across the four gaps on average, from 0.736 at gap 7 to 1.000 at gap 49. FSR at fixed coverage is non-monotonic across intermediate gaps. This pattern supports a hidden-state separability effect and leaves the exact safety-evidence aging law unresolved.

The threshold operating point is still unsuitable for the main claim because accepted coverage varies by seed and gap. Fixed-coverage risk is the primary v2 metric. Future versions need validation calibration, accepted-count reporting, and paired cluster bootstrap for the difference between history-aware and current-only.

## Reviewer-style v2 score

| dimension | score | comment |
|---|---:|---|
| importance | 9/10 | The experiment tests whether latent world state changes safety decisions |
| problem formulation | 9/10 | Current-view-matched counterfactuals and fixed-coverage FSR are clear |
| novelty | 8/15 | The mechanism is sharper, while the model remains close to recurrent memory plus a risk head |
| mechanistic evidence | 12/20 | Hidden state improves action-risk ranking across seeds, while the gap law remains incomplete |
| experimental rigor | 11/15 | Physical trajectories, independent collision labels, three seeds, and fixed coverage are included |
| generative world-model relevance | 7/15 | The ConvGRU future predictor is useful for validation, with video-latent validation still pending |
| controls and analysis | 9/10 | Current-only is a clean paired control, with calibration and surgery controls still needed |
| reproducibility | 9/10 | Config, checkpoints, per-seed metrics, and device metadata are recorded |
| **total** | **74/100** | **Promising result, major revision remains necessary** |

## v2 decision

The result passes the narrow v2 go criterion. History-aware hidden state improves action-conditioned risk ranking against current-frame-only under physically executed trajectories and fixed coverage.

The result does not yet pass the full mechanism criterion. The next experiment must establish that the improvement comes from retained safety evidence, quantify its age dependence with paired uncertainty, and survive hidden-state surgery and action permutation controls.

## v3 acceptance criteria

1. Add validation calibration and paired episode-bootstrap confidence intervals for FSR differences.
2. Add history surgery that removes or masks the event-bearing hidden information while preserving current RGB.
3. Add action permutation and random-history controls to the physical v2 dataset.
4. Use a balanced set of event distances, obstacle geometries, detours, and sensor noise.
5. Report future-frame divergence after the candidate action in addition to risk-head metrics.
6. Add a small patch-token or video-latent world-model variant to test generative-model relevance.
7. Preserve fixed-coverage and matched-task-progress evaluation for every intervention result.

