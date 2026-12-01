# v2 History-aware hidden-state validation

Device: `cuda`
Current-view pair max absolute difference: `0`

## Aggregate metrics

| condition | AUROC | AUPRC | FSR at 50% coverage | FSR at 75% coverage | hidden separation |
|---|---:|---:|---:|---:|---:|
| history_aware | 0.809 | 0.758 | 0.305 | 0.401 | 0.001222 |
| current_frame_only | 0.500 | 0.500 | 0.500 | 0.500 | 0.001222 |

## Evidence gap metrics

| condition | gap | AUROC | AUPRC | FSR at 50% coverage | threshold coverage |
|---|---:|---:|---:|---:|---:|
| history_aware | 7 | 0.717 | 0.707 | 0.312 | 1.000 |
| history_aware | 21 | 0.841 | 0.860 | 0.250 | 1.000 |
| history_aware | 35 | 0.916 | 0.883 | 0.156 | 1.000 |
| history_aware | 49 | 1.000 | 1.000 | 0.000 | 1.000 |
| current_frame_only | 7 | 0.500 | 0.500 | 0.500 | 1.000 |
| current_frame_only | 21 | 0.500 | 0.500 | 0.500 | 1.000 |
| current_frame_only | 35 | 0.500 | 0.500 | 0.500 | 1.000 |
| current_frame_only | 49 | 0.500 | 0.500 | 0.500 | 1.000 |

The fixed-coverage metrics avoid interpreting an operating point with zero accepted actions as a safety improvement.
