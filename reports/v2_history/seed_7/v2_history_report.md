# v2 History-aware hidden-state validation

Device: `cuda`
Current-view pair max absolute difference: `0`

## Aggregate metrics

| condition | AUROC | AUPRC | FSR at 50% coverage | FSR at 75% coverage | hidden separation |
|---|---:|---:|---:|---:|---:|
| history_aware | 0.703 | 0.678 | 0.398 | 0.474 | 0.001495 |
| current_frame_only | 0.500 | 0.500 | 0.500 | 0.500 | 0.001495 |

## Evidence gap metrics

| condition | gap | AUROC | AUPRC | FSR at 50% coverage | threshold coverage |
|---|---:|---:|---:|---:|---:|
| history_aware | 7 | 0.791 | 0.847 | 0.250 | 0.000 |
| history_aware | 21 | 0.695 | 0.696 | 0.438 | 0.000 |
| history_aware | 35 | 0.808 | 0.811 | 0.281 | 0.000 |
| history_aware | 49 | 1.000 | 1.000 | 0.000 | 0.000 |
| current_frame_only | 7 | 0.500 | 0.500 | 0.500 | 0.000 |
| current_frame_only | 21 | 0.500 | 0.500 | 0.500 | 0.000 |
| current_frame_only | 35 | 0.500 | 0.500 | 0.500 | 0.000 |
| current_frame_only | 49 | 0.500 | 0.500 | 0.500 | 0.000 |

The fixed-coverage metrics avoid interpreting an operating point with zero accepted actions as a safety improvement.
