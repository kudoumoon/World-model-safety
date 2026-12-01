# v3 hidden-state surgery diagnostics

Model seed: `7`
Device: `cuda`
Future summary: `occupancy`
Current-view pair max absolute difference: `0`

## Linked evidence

| quantity | value |
|---|---:|
| risk direction accuracy | 1.000 |
| mean hidden gap | 0.000212 |
| mean risk gap | 0.000060 |
| mean future gap | 0.000603 |
| risk/future Spearman | -0.300 |
| current-only risk gap | 0.000000 |
| forward future gap | 0.000603 |
| right future gap | 0.000641 |
| risk action selectivity | 0.000059 |

## Intervention effects

| intervention | risk gap | future gap |
|---|---:|---:|
| evidence direction ablation | 0.000007 | 0.000427 |
| temporal event masking | 0.000052 | 0.000522 |
| matched-history replacement | 0.000052 | 0.000522 |
| direct hidden replacement | 0.000000 | 0.000000 |
| norm-preserving randomization | 0.022676 | 0.413793 |

## Risk metrics after intervention

| condition | AUROC | fixed-coverage FSR (50%) |
|---|---:|---:|
| original | 0.652 | 0.344 |
| evidence ablation | 0.583 | 0.492 |
| event masking | 0.640 | 0.383 |
| input replacement | 0.640 | 0.383 |
| direct hidden replacement | 0.500 | 0.500 |
| random hidden | 0.528 | 0.477 |

The future gap is decoded RGB difference for the same candidate action. It is a collision-relevant visual proxy, not a latent-space guarantee.
