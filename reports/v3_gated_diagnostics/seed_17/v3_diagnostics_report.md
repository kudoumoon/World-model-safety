# v3 hidden-state surgery diagnostics

Model seed: `17`
Device: `cuda`
Future summary: `swept_occupancy`
Current-view pair max absolute difference: `0`

## Linked evidence

| quantity | value |
|---|---:|
| risk direction accuracy | 1.000 |
| mean hidden gap | 0.000236 |
| mean risk gap | 0.000101 |
| mean future gap | 0.000156 |
| risk/future Spearman | 0.794 |
| current-only risk gap | 0.000000 |
| forward future gap | 0.000156 |
| right future gap | 0.000135 |
| risk action selectivity | 0.000099 |

## Intervention effects

| intervention | risk gap | future gap |
|---|---:|---:|
| evidence direction ablation | 0.000005 | 0.000043 |
| temporal event masking | 0.000096 | 0.000161 |
| matched-history replacement | 0.000096 | 0.000161 |
| direct hidden replacement | 0.000000 | 0.000000 |
| norm-preserving randomization | 0.025221 | 0.259013 |

## Risk metrics after intervention

| condition | AUROC | fixed-coverage FSR (50%) |
|---|---:|---:|
| original | 0.607 | 0.469 |
| evidence ablation | 0.458 | 0.500 |
| event masking | 0.602 | 0.469 |
| input replacement | 0.602 | 0.469 |
| direct hidden replacement | 0.500 | 0.500 |
| random hidden | 0.480 | 0.523 |

The future gap is decoded RGB difference for the same candidate action. It is a collision-relevant visual proxy, not a latent-space guarantee.
