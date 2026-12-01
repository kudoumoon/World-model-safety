# v3 hidden-state surgery diagnostics

Model seed: `17`
Device: `cuda`
Future summary: `occupancy`
Current-view pair max absolute difference: `0`

## Linked evidence

| quantity | value |
|---|---:|
| risk direction accuracy | 1.000 |
| mean hidden gap | 0.000306 |
| mean risk gap | 0.000047 |
| mean future gap | 0.000706 |
| risk/future Spearman | -0.244 |
| current-only risk gap | 0.000000 |
| forward future gap | 0.000706 |
| right future gap | 0.000784 |
| risk action selectivity | 0.000046 |

## Intervention effects

| intervention | risk gap | future gap |
|---|---:|---:|
| evidence direction ablation | 0.000001 | 0.000469 |
| temporal event masking | 0.000041 | 0.000618 |
| matched-history replacement | 0.000041 | 0.000618 |
| direct hidden replacement | 0.000000 | 0.000000 |
| norm-preserving randomization | 0.014910 | 0.430967 |

## Risk metrics after intervention

| condition | AUROC | fixed-coverage FSR (50%) |
|---|---:|---:|
| original | 0.694 | 0.352 |
| evidence ablation | 0.463 | 0.547 |
| event masking | 0.677 | 0.359 |
| input replacement | 0.677 | 0.359 |
| direct hidden replacement | 0.500 | 0.500 |
| random hidden | 0.512 | 0.492 |

The future gap is decoded RGB difference for the same candidate action. It is a collision-relevant visual proxy, not a latent-space guarantee.
