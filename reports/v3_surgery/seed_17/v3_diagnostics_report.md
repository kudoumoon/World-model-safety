# v3 hidden-state surgery diagnostics

Model seed: `17`
Device: `cuda`
Current-view pair max absolute difference: `0`

## Linked evidence

| quantity | value |
|---|---:|
| risk direction accuracy | 1.000 |
| mean hidden gap | 0.001222 |
| mean risk gap | 0.000043 |
| mean future gap | 0.000617 |
| risk/future Spearman | 0.993 |
| current-only risk gap | 0.000000 |
| forward future gap | 0.000617 |
| right future gap | 0.000615 |

## Intervention effects

| intervention | risk gap | future gap |
|---|---:|---:|
| evidence direction ablation | 0.000001 | 0.000005 |
| temporal event masking | 0.000038 | 0.000545 |
| matched-history replacement | 0.000038 | 0.000545 |
| direct hidden replacement | 0.000000 | 0.000000 |
| norm-preserving randomization | 0.002721 | 0.030546 |

## Risk metrics after intervention

| condition | AUROC | fixed-coverage FSR (50%) |
|---|---:|---:|
| original | 0.809 | 0.305 |
| evidence ablation | 0.650 | 0.367 |
| event masking | 0.786 | 0.336 |
| input replacement | 0.786 | 0.336 |
| direct hidden replacement | 0.500 | 0.500 |
| random hidden | 0.483 | 0.523 |

The future gap is decoded RGB difference for the same candidate action. It is a collision-relevant visual proxy, not a latent-space guarantee.
