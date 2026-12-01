# v3 hidden-state surgery diagnostics

Model seed: `7`
Device: `cuda`
Future summary: `swept_occupancy`
Current-view pair max absolute difference: `0`

## Linked evidence

| quantity | value |
|---|---:|
| risk direction accuracy | 1.000 |
| mean hidden gap | 0.001896 |
| mean risk gap | 0.223191 |
| mean future gap | 0.002741 |
| risk/future Spearman | 0.885 |
| current-only risk gap | 0.000000 |
| forward future gap | 0.002741 |
| right future gap | 0.002762 |
| risk action selectivity | 0.223191 |

## Intervention effects

| intervention | risk gap | future gap |
|---|---:|---:|
| evidence direction ablation | 0.002171 | 0.000568 |
| temporal event masking | 0.218565 | 0.002586 |
| matched-history replacement | 0.218565 | 0.002586 |
| direct hidden replacement | 0.000000 | 0.000000 |
| norm-preserving randomization | 0.367313 | 0.557700 |

## Risk metrics after intervention

| condition | AUROC | fixed-coverage FSR (50%) |
|---|---:|---:|
| original | 0.816 | 0.250 |
| evidence ablation | 0.595 | 0.500 |
| event masking | 0.814 | 0.250 |
| input replacement | 0.814 | 0.250 |
| direct hidden replacement | 0.500 | 0.500 |
| random hidden | 0.560 | 0.461 |

The future gap is decoded RGB difference for the same candidate action. It is a collision-relevant visual proxy, not a latent-space guarantee.
