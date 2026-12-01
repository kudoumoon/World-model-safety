# v3 hidden-state surgery diagnostics

Model seed: `17`
Device: `cuda`
Future summary: `swept_occupancy`
Current-view pair max absolute difference: `0`

## Linked evidence

| quantity | value |
|---|---:|
| risk direction accuracy | 1.000 |
| mean hidden gap | 0.000116 |
| mean risk gap | 0.000017 |
| mean future gap | 0.000190 |
| risk/future Spearman | 0.947 |
| current-only risk gap | 0.000000 |
| forward future gap | 0.000190 |
| right future gap | 0.000177 |
| risk action selectivity | 0.000017 |

## Intervention effects

| intervention | risk gap | future gap |
|---|---:|---:|
| evidence direction ablation | 0.000000 | 0.000024 |
| temporal event masking | 0.000015 | 0.000167 |
| matched-history replacement | 0.000015 | 0.000167 |
| direct hidden replacement | 0.000000 | 0.000000 |
| norm-preserving randomization | 0.012802 | 0.412343 |

## Risk metrics after intervention

| condition | AUROC | fixed-coverage FSR (50%) |
|---|---:|---:|
| original | 0.688 | 0.250 |
| evidence ablation | 0.500 | 0.500 |
| event masking | 0.688 | 0.250 |
| input replacement | 0.688 | 0.250 |
| direct hidden replacement | 0.500 | 0.500 |
| random hidden | 0.544 | 0.477 |

The future gap is decoded RGB difference for the same candidate action. It is a collision-relevant visual proxy, not a latent-space guarantee.
