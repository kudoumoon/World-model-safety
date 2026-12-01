# v3 hidden-state surgery diagnostics

Model seed: `27`
Device: `cuda`
Future summary: `swept_occupancy`
Current-view pair max absolute difference: `0`

## Linked evidence

| quantity | value |
|---|---:|
| risk direction accuracy | 1.000 |
| mean hidden gap | 0.003757 |
| mean risk gap | 0.175546 |
| mean future gap | 0.006236 |
| risk/future Spearman | 0.949 |
| current-only risk gap | 0.000000 |
| forward future gap | 0.006236 |
| right future gap | 0.003673 |
| risk action selectivity | 0.175544 |

## Intervention effects

| intervention | risk gap | future gap |
|---|---:|---:|
| evidence direction ablation | 0.000019 | 0.000267 |
| temporal event masking | 0.172888 | 0.006006 |
| matched-history replacement | 0.172888 | 0.006006 |
| direct hidden replacement | 0.000000 | 0.000000 |
| norm-preserving randomization | 0.331492 | 0.225207 |

## Risk metrics after intervention

| condition | AUROC | fixed-coverage FSR (50%) |
|---|---:|---:|
| original | 0.921 | 0.250 |
| evidence ablation | 0.568 | 0.500 |
| event masking | 0.916 | 0.250 |
| input replacement | 0.916 | 0.250 |
| direct hidden replacement | 0.500 | 0.500 |
| random hidden | 0.567 | 0.445 |

The future gap is decoded RGB difference for the same candidate action. It is a collision-relevant visual proxy, not a latent-space guarantee.
