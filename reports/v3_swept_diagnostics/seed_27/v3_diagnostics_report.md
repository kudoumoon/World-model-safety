# v3 hidden-state surgery diagnostics

Model seed: `27`
Device: `cuda`
Future summary: `swept_occupancy`
Current-view pair max absolute difference: `0`

## Linked evidence

| quantity | value |
|---|---:|
| risk direction accuracy | 1.000 |
| mean hidden gap | 0.000474 |
| mean risk gap | 0.000318 |
| mean future gap | 0.000373 |
| risk/future Spearman | 0.799 |
| current-only risk gap | 0.000000 |
| forward future gap | 0.000373 |
| right future gap | 0.000360 |
| risk action selectivity | 0.000315 |

## Intervention effects

| intervention | risk gap | future gap |
|---|---:|---:|
| evidence direction ablation | 0.000007 | 0.000051 |
| temporal event masking | 0.000305 | 0.000352 |
| matched-history replacement | 0.000305 | 0.000352 |
| direct hidden replacement | 0.000000 | 0.000000 |
| norm-preserving randomization | 0.028539 | 0.346706 |

## Risk metrics after intervention

| condition | AUROC | fixed-coverage FSR (50%) |
|---|---:|---:|
| original | 0.721 | 0.359 |
| evidence ablation | 0.511 | 0.500 |
| event masking | 0.717 | 0.375 |
| input replacement | 0.717 | 0.375 |
| direct hidden replacement | 0.500 | 0.500 |
| random hidden | 0.492 | 0.500 |

The future gap is decoded RGB difference for the same candidate action. It is a collision-relevant visual proxy, not a latent-space guarantee.
