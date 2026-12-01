# v3 hidden-state surgery diagnostics

Model seed: `17`
Device: `cuda`
Current-view pair max absolute difference: `0`

## Linked evidence

| quantity | value |
|---|---:|
| risk direction accuracy | 1.000 |
| mean hidden gap | 0.000016 |
| mean risk gap | 0.000005 |
| mean future gap | 0.000007 |
| risk/future Spearman | -0.020 |
| current-only risk gap | 0.000000 |
| forward future gap | 0.000007 |
| right future gap | 0.000006 |
| risk action selectivity | 0.000004 |

## Intervention effects

| intervention | risk gap | future gap |
|---|---:|---:|
| evidence direction ablation | 0.000000 | 0.000000 |
| temporal event masking | 0.000004 | 0.000006 |
| matched-history replacement | 0.000004 | 0.000006 |
| direct hidden replacement | 0.000000 | 0.000000 |
| norm-preserving randomization | 0.017966 | 0.024428 |

## Risk metrics after intervention

| condition | AUROC | fixed-coverage FSR (50%) |
|---|---:|---:|
| original | 0.804 | 0.312 |
| evidence ablation | 0.503 | 0.492 |
| event masking | 0.787 | 0.328 |
| input replacement | 0.787 | 0.328 |
| direct hidden replacement | 0.500 | 0.500 |
| random hidden | 0.463 | 0.562 |

The future gap is decoded RGB difference for the same candidate action. It is a collision-relevant visual proxy, not a latent-space guarantee.
