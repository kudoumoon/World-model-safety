# v3 hidden-state surgery diagnostics

Model seed: `7`
Device: `cuda`
Current-view pair max absolute difference: `0`

## Linked evidence

| quantity | value |
|---|---:|
| risk direction accuracy | 1.000 |
| mean hidden gap | 0.000151 |
| mean risk gap | 0.000033 |
| mean future gap | 0.000062 |
| risk/future Spearman | -0.542 |
| current-only risk gap | 0.000000 |
| forward future gap | 0.000062 |
| right future gap | 0.000062 |
| risk action selectivity | 0.000024 |

## Intervention effects

| intervention | risk gap | future gap |
|---|---:|---:|
| evidence direction ablation | 0.000000 | 0.000001 |
| temporal event masking | 0.000030 | 0.000056 |
| matched-history replacement | 0.000030 | 0.000056 |
| direct hidden replacement | 0.000000 | 0.000000 |
| norm-preserving randomization | 0.017036 | 0.028031 |

## Risk metrics after intervention

| condition | AUROC | fixed-coverage FSR (50%) |
|---|---:|---:|
| original | 0.725 | 0.406 |
| evidence ablation | 0.522 | 0.484 |
| event masking | 0.709 | 0.414 |
| input replacement | 0.709 | 0.414 |
| direct hidden replacement | 0.500 | 0.500 |
| random hidden | 0.521 | 0.461 |

The future gap is decoded RGB difference for the same candidate action. It is a collision-relevant visual proxy, not a latent-space guarantee.
