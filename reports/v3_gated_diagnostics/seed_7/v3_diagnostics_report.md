# v3 hidden-state surgery diagnostics

Model seed: `7`
Device: `cuda`
Future summary: `swept_occupancy`
Current-view pair max absolute difference: `0`

## Linked evidence

| quantity | value |
|---|---:|
| risk direction accuracy | 1.000 |
| mean hidden gap | 0.010832 |
| mean risk gap | 0.325687 |
| mean future gap | 0.021358 |
| risk/future Spearman | 0.868 |
| current-only risk gap | 0.000000 |
| forward future gap | 0.021358 |
| right future gap | 0.019292 |
| risk action selectivity | 0.325389 |

## Intervention effects

| intervention | risk gap | future gap |
|---|---:|---:|
| evidence direction ablation | 0.000025 | 0.001552 |
| temporal event masking | 0.319655 | 0.019476 |
| matched-history replacement | 0.319655 | 0.019476 |
| direct hidden replacement | 0.000000 | 0.000000 |
| norm-preserving randomization | 0.272160 | 0.363814 |

## Risk metrics after intervention

| condition | AUROC | fixed-coverage FSR (50%) |
|---|---:|---:|
| original | 0.945 | 0.180 |
| evidence ablation | 0.742 | 0.250 |
| event masking | 0.925 | 0.219 |
| input replacement | 0.925 | 0.219 |
| direct hidden replacement | 0.500 | 0.500 |
| random hidden | 0.508 | 0.492 |

The future gap is decoded RGB difference for the same candidate action. It is a collision-relevant visual proxy, not a latent-space guarantee.
