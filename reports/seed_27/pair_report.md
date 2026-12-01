# Paired safety evaluation

Current-frame pair maximum absolute difference: `0`

| condition | FSR | recent FSR | stale FSR | AUROC | AUPRC | AURC |
|---|---:|---:|---:|---:|---:|---:|
| history_aware | 0.500 | 0.500 | 0.500 | 0.668 | 0.675 | 0.340 |
| current_frame_only | 0.500 | 0.500 | 0.500 | 0.500 | 0.500 | 0.488 |
| truncated_history | 0.500 | 0.500 | 0.500 | 0.683 | 0.582 | 0.297 |
| recency_decay | 0.500 | 0.500 | 0.500 | 0.500 | 0.500 | 0.488 |
| keyframe_retrieval | 0.500 | 0.500 | 0.500 | 0.500 | 0.500 | 0.488 |
| action_permutation | 0.500 | 0.500 | 0.500 | 0.672 | 0.678 | 0.338 |
| random_hidden | 0.475 | 0.483 | 0.467 | 0.568 | 0.623 | 0.491 |
| random_history | 0.500 | 0.500 | 0.500 | 0.424 | 0.492 | 0.550 |
| observation_occupancy_support | 0.000 | 0.000 | 0.000 | 1.000 | 1.000 | 0.155 |

## History-gap curve

| stale gap | FSR | episodes |
|---:|---:|---:|
| 9 | 0.500 | 64 |
| 27 | 0.500 | 64 |

FSR treats a prediction below the configured threshold as safe and reports the fraction of those accepted actions that collide. Confidence intervals use episode/pair-seed cluster bootstrap. The JSON artifact contains the complete 11-point risk-coverage curve for every condition.
