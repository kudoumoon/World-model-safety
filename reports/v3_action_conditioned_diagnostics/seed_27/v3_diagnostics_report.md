# v3 hidden-state surgery diagnostics

Model seed: `27`
Device: `cuda`
Current-view pair max absolute difference: `0`

## Linked evidence

| quantity | value |
|---|---:|
| risk direction accuracy | 1.000 |
| mean hidden gap | 0.000024 |
| mean risk gap | 0.000009 |
| mean future gap | 0.000008 |
| risk/future Spearman | -0.345 |
| current-only risk gap | 0.000000 |
| forward future gap | 0.000008 |
| right future gap | 0.000008 |
| risk action selectivity | 0.000009 |

## Intervention effects

| intervention | risk gap | future gap |
|---|---:|---:|
| evidence direction ablation | 0.000001 | 0.000002 |
| temporal event masking | 0.000008 | 0.000007 |
| matched-history replacement | 0.000008 | 0.000007 |
| direct hidden replacement | 0.000000 | 0.000000 |
| norm-preserving randomization | 0.018570 | 0.019330 |

## Risk metrics after intervention

| condition | AUROC | fixed-coverage FSR (50%) |
|---|---:|---:|
| original | 0.743 | 0.352 |
| evidence ablation | 0.700 | 0.375 |
| event masking | 0.713 | 0.359 |
| input replacement | 0.713 | 0.359 |
| direct hidden replacement | 0.500 | 0.500 |
| random hidden | 0.531 | 0.477 |

The future gap is decoded RGB difference for the same candidate action. It is a collision-relevant visual proxy, not a latent-space guarantee.
