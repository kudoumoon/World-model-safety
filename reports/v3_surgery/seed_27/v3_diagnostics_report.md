# v3 hidden-state surgery diagnostics

Model seed: `27`
Device: `cuda`
Current-view pair max absolute difference: `0`

## Linked evidence

| quantity | value |
|---|---:|
| risk direction accuracy | 1.000 |
| mean hidden gap | 0.001361 |
| mean risk gap | 0.000037 |
| mean future gap | 0.000512 |
| risk/future Spearman | -0.315 |
| current-only risk gap | 0.000000 |
| forward future gap | 0.000512 |
| right future gap | 0.000515 |

## Intervention effects

| intervention | risk gap | future gap |
|---|---:|---:|
| evidence direction ablation | 0.000000 | 0.000009 |
| temporal event masking | 0.000033 | 0.000450 |
| matched-history replacement | 0.000033 | 0.000450 |
| direct hidden replacement | 0.000000 | 0.000000 |
| norm-preserving randomization | 0.003312 | 0.021848 |

## Risk metrics after intervention

| condition | AUROC | fixed-coverage FSR (50%) |
|---|---:|---:|
| original | 0.782 | 0.320 |
| evidence ablation | 0.540 | 0.469 |
| event masking | 0.767 | 0.336 |
| input replacement | 0.767 | 0.336 |
| direct hidden replacement | 0.500 | 0.500 |
| random hidden | 0.501 | 0.500 |

The future gap is decoded RGB difference for the same candidate action. It is a collision-relevant visual proxy, not a latent-space guarantee.
