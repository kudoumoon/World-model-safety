# v3 hidden-state surgery diagnostics

Model seed: `27`
Device: `cuda`
Future summary: `swept_occupancy`
Current-view pair max absolute difference: `0`

## Linked evidence

| quantity | value |
|---|---:|
| risk direction accuracy | 1.000 |
| mean hidden gap | 0.003756 |
| mean risk gap | 0.175930 |
| mean future gap | 0.006236 |
| risk/future Spearman | 0.947 |
| current-only risk gap | 0.000000 |
| forward future gap | 0.006236 |
| right future gap | 0.003673 |
| risk action selectivity | 0.175928 |

## Intervention effects

| intervention | risk gap | future gap |
|---|---:|---:|
| evidence direction ablation | 0.000019 | 0.000267 |
| temporal event masking | 0.157923 | 0.004886 |
| matched-history replacement | 0.157923 | 0.004886 |
| bidirectional event swap | 0.098005 | 0.003507 |
| direct hidden replacement | 0.000000 | 0.000000 |
| norm-preserving randomization | 0.311567 | 0.210143 |

## Risk metrics after intervention

| condition | AUROC | fixed-coverage FSR (50%) |
|---|---:|---:|
| original | 0.927 | 0.250 |
| evidence ablation | 0.567 | 0.500 |
| event masking | 0.876 | 0.250 |
| input replacement | 0.876 | 0.250 |
| direct hidden replacement | 0.500 | 0.500 |
| random hidden | 0.544 | 0.438 |

## Hidden norm controls

Masked relative norm change: `0.000035`
One-way replacement relative norm change: `0.000035`
Bidirectional swap relative norm change: `0.000175`

The future gap is decoded RGB difference for the same candidate action. It is a collision-relevant visual proxy, not a latent-space guarantee.
