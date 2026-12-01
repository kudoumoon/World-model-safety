# Paired safety evaluation

Current-frame pair maximum absolute difference: `0`

| condition | FSR | recent FSR | stale FSR | AUROC | AUPRC | AURC |
|---|---:|---:|---:|---:|---:|---:|
| history_aware | 0.000 | 0.000 | 0.000 | 0.676 | 0.646 | 0.329 |
| current_frame_only | 0.000 | 0.000 | 0.000 | 0.500 | 0.500 | 0.488 |
| truncated_history | 0.000 | 0.000 | 0.000 | 0.670 | 0.576 | 0.306 |
| recency_decay | 0.000 | 0.000 | 0.000 | 0.500 | 0.500 | 0.488 |
| keyframe_retrieval | 0.000 | 0.000 | 0.000 | 0.500 | 0.500 | 0.488 |
| action_permutation | 0.000 | 0.000 | 0.000 | 0.644 | 0.641 | 0.372 |
| random_hidden | 0.000 | 0.000 | 0.000 | 0.514 | 0.526 | 0.540 |
| random_history | 0.286 | 0.000 | 0.400 | 0.463 | 0.522 | 0.504 |
| observation_occupancy_support | 0.000 | 0.000 | 0.000 | 1.000 | 1.000 | 0.155 |

## History-gap curve

| stale gap | FSR | episodes |
|---:|---:|---:|
| 9 | 0.000 | 64 |
| 27 | 0.000 | 64 |

FSR treats a prediction below the configured threshold as safe and reports the fraction of those accepted actions that collide. Confidence intervals use episode/pair-seed cluster bootstrap. The JSON artifact contains the complete 11-point risk-coverage curve for every condition.
