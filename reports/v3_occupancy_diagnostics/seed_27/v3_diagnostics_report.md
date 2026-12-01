# v3 hidden-state surgery diagnostics

Model seed: `27`
Device: `cuda`
Future summary: `occupancy`
Current-view pair max absolute difference: `0`

## Linked evidence

| quantity | value |
|---|---:|
| risk direction accuracy | 1.000 |
| mean hidden gap | 0.000281 |
| mean risk gap | 0.000125 |
| mean future gap | 0.000816 |
| risk/future Spearman | 0.356 |
| current-only risk gap | 0.000000 |
| forward future gap | 0.000816 |
| right future gap | 0.000758 |
| risk action selectivity | 0.000125 |

## Intervention effects

| intervention | risk gap | future gap |
|---|---:|---:|
| evidence direction ablation | 0.000027 | 0.000263 |
| temporal event masking | 0.000114 | 0.000726 |
| matched-history replacement | 0.000114 | 0.000726 |
| direct hidden replacement | 0.000000 | 0.000000 |
| norm-preserving randomization | 0.022472 | 0.403833 |

## Risk metrics after intervention

| condition | AUROC | fixed-coverage FSR (50%) |
|---|---:|---:|
| original | 0.808 | 0.258 |
| evidence ablation | 0.780 | 0.250 |
| event masking | 0.805 | 0.258 |
| input replacement | 0.805 | 0.258 |
| direct hidden replacement | 0.500 | 0.500 |
| random hidden | 0.506 | 0.492 |

The future gap is decoded RGB difference for the same candidate action. It is a collision-relevant visual proxy, not a latent-space guarantee.
