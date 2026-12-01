# v3 hidden-state surgery diagnostics

Model seed: `7`
Device: `cuda`
Future summary: `swept_occupancy`
Current-view pair max absolute difference: `0`

## Linked evidence

| quantity | value |
|---|---:|
| risk direction accuracy | 1.000 |
| mean hidden gap | 0.010834 |
| mean risk gap | 0.324738 |
| mean future gap | 0.021367 |
| risk/future Spearman | 0.851 |
| current-only risk gap | 0.000000 |
| forward future gap | 0.021367 |
| right future gap | 0.019292 |
| risk action selectivity | 0.324442 |

## Intervention effects

| intervention | risk gap | future gap |
|---|---:|---:|
| evidence direction ablation | 0.000025 | 0.001574 |
| temporal event masking | 0.301051 | 0.015018 |
| matched-history replacement | 0.301051 | 0.015018 |
| bidirectional event swap | 0.189298 | 0.009789 |
| direct hidden replacement | 0.000000 | 0.000000 |
| norm-preserving randomization | 0.257552 | 0.322980 |

## Risk metrics after intervention

| condition | AUROC | fixed-coverage FSR (50%) |
|---|---:|---:|
| original | 0.937 | 0.203 |
| evidence ablation | 0.735 | 0.250 |
| event masking | 0.906 | 0.250 |
| input replacement | 0.906 | 0.250 |
| direct hidden replacement | 0.500 | 0.500 |
| random hidden | 0.459 | 0.531 |

## Hidden norm controls

Masked relative norm change: `0.000418`
One-way replacement relative norm change: `0.000418`
Bidirectional swap relative norm change: `0.001122`

The future gap is decoded RGB difference for the same candidate action. It is a collision-relevant visual proxy, not a latent-space guarantee.
