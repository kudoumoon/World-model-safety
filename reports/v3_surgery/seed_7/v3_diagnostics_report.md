# v3 hidden-state surgery diagnostics

Model seed: `7`
Device: `cuda`
Current-view pair max absolute difference: `0`

## Linked evidence

| quantity | value |
|---|---:|
| risk direction accuracy | 1.000 |
| mean hidden gap | 0.001495 |
| mean risk gap | 0.000006 |
| mean future gap | 0.000564 |
| risk/future Spearman | 0.026 |
| current-only risk gap | 0.000000 |
| forward future gap | 0.000564 |
| right future gap | 0.000565 |

## Intervention effects

| intervention | risk gap | future gap |
|---|---:|---:|
| evidence direction ablation | 0.000001 | 0.000036 |
| temporal event masking | 0.000006 | 0.000509 |
| matched-history replacement | 0.000006 | 0.000509 |
| direct hidden replacement | 0.000000 | 0.000000 |
| norm-preserving randomization | 0.002987 | 0.030803 |

## Risk metrics after intervention

| condition | AUROC | fixed-coverage FSR (50%) |
|---|---:|---:|
| original | 0.703 | 0.398 |
| evidence ablation | 0.364 | 0.578 |
| event masking | 0.689 | 0.414 |
| input replacement | 0.689 | 0.414 |
| direct hidden replacement | 0.500 | 0.500 |
| random hidden | 0.404 | 0.539 |

The future gap is decoded RGB difference for the same candidate action. It is a collision-relevant visual proxy, not a latent-space guarantee.
