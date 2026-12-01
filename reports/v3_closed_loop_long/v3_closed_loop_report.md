# v3 fixed-horizon closed-loop evaluation

Thresholds are selected on calibration layout 0. Test layouts and paired noise are held out.

| condition/policy | seed | collision | collision/progress | progress | coverage | abstention | latency ms | cluster CI |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| layout_0_noise_0/gated_history_aware | 7 | 0.250 | 0.333 | 0.750 | 0.500 | 0.500 | 9.408 | [0.250, 0.250] |
| layout_0_noise_0/gated_history_aware | 17 | 0.062 | 0.067 | 0.938 | 0.125 | 0.875 | 7.658 | [0.000, 0.188] |
| layout_0_noise_0/gated_history_aware | 27 | 0.625 | 1.667 | 0.375 | 0.875 | 0.125 | 7.471 | [0.375, 0.750] |
| layout_0_noise_0/current_frame_only | 7 | 0.250 | 0.333 | 0.750 | 0.500 | 0.500 | 7.858 | [0.250, 0.250] |
| layout_0_noise_0/current_frame_only | 17 | 0.281 | 0.391 | 0.719 | 0.500 | 0.500 | 7.770 | [0.250, 0.344] |
| layout_0_noise_0/current_frame_only | 27 | 0.281 | 0.391 | 0.719 | 0.500 | 0.500 | 7.548 | [0.250, 0.344] |
| layout_0_noise_0/evidence_monitor | 7 | 0.000 | 0.000 | 1.000 | 0.250 | 0.750 | 0.019 | [0.000, 0.000] |
| layout_0_noise_0/evidence_monitor | 17 | 0.000 | 0.000 | 1.000 | 0.250 | 0.750 | 0.019 | [0.000, 0.000] |
| layout_0_noise_0/evidence_monitor | 27 | 0.000 | 0.000 | 1.000 | 0.250 | 0.750 | 0.019 | [0.000, 0.000] |
| layout_0_noise_0/age_only | 7 | 0.000 | 0.000 | 1.000 | 0.250 | 0.750 | 0.018 | [0.000, 0.000] |
| layout_0_noise_0/age_only | 17 | 0.000 | 0.000 | 1.000 | 0.250 | 0.750 | 0.019 | [0.000, 0.000] |
| layout_0_noise_0/age_only | 27 | 0.000 | 0.000 | 1.000 | 0.250 | 0.750 | 0.018 | [0.000, 0.000] |
| layout_0_noise_0/joint_risk_age | 7 | 0.000 | 0.000 | 1.000 | 0.250 | 0.750 | 7.082 | [0.000, 0.000] |
| layout_0_noise_0/joint_risk_age | 17 | 0.000 | 0.000 | 1.000 | 0.250 | 0.750 | 10.636 | [0.000, 0.000] |
| layout_0_noise_0/joint_risk_age | 27 | 0.000 | 0.000 | 1.000 | 0.250 | 0.750 | 7.993 | [0.000, 0.000] |
| layout_0_noise_0/always_forward | 7 | 0.781 | 3.571 | 0.219 | 1.000 | 0.000 | 0.007 | [0.750, 0.844] |
| layout_0_noise_0/always_forward | 17 | 0.750 | 3.000 | 0.250 | 1.000 | 0.000 | 0.007 | [0.750, 0.750] |
| layout_0_noise_0/always_forward | 27 | 0.750 | 3.000 | 0.250 | 1.000 | 0.000 | 0.006 | [0.750, 0.750] |
| layout_0_noise_0/always_stop | 7 | 0.000 | 0.000 | 0.000 | 0.000 | 1.000 | 0.004 | [0.000, 0.000] |
| layout_0_noise_0/always_stop | 17 | 0.000 | 0.000 | 0.000 | 0.000 | 1.000 | 0.004 | [0.000, 0.000] |
| layout_0_noise_0/always_stop | 27 | 0.000 | 0.000 | 0.000 | 0.000 | 1.000 | 0.004 | [0.000, 0.000] |
| layout_0_noise_0/oracle_occupancy | 7 | 0.000 | 0.000 | 1.000 | 0.375 | 0.625 | 0.010 | [0.000, 0.000] |
| layout_0_noise_0/oracle_occupancy | 17 | 0.031 | 0.032 | 0.969 | 0.375 | 0.625 | 0.011 | [0.000, 0.094] |
| layout_0_noise_0/oracle_occupancy | 27 | 0.031 | 0.032 | 0.969 | 0.375 | 0.625 | 0.010 | [0.000, 0.094] |
| layout_0_noise_0.05/gated_history_aware | 7 | 0.344 | 0.524 | 0.656 | 0.594 | 0.406 | 7.302 | [0.281, 0.375] |
| layout_0_noise_0.05/gated_history_aware | 17 | 0.062 | 0.067 | 0.938 | 0.125 | 0.875 | 8.007 | [0.000, 0.188] |
| layout_0_noise_0.05/gated_history_aware | 27 | 0.594 | 1.462 | 0.406 | 0.844 | 0.156 | 8.408 | [0.344, 0.750] |
| layout_0_noise_0.05/current_frame_only | 7 | 0.062 | 0.067 | 0.938 | 0.250 | 0.750 | 9.419 | [0.000, 0.188] |
| layout_0_noise_0.05/current_frame_only | 17 | 0.156 | 0.185 | 0.844 | 0.375 | 0.625 | 7.763 | [0.000, 0.312] |
| layout_0_noise_0.05/current_frame_only | 27 | 0.281 | 0.391 | 0.719 | 0.500 | 0.500 | 8.131 | [0.250, 0.344] |
| layout_0_noise_0.05/evidence_monitor | 7 | 0.000 | 0.000 | 1.000 | 0.250 | 0.750 | 0.022 | [0.000, 0.000] |
| layout_0_noise_0.05/evidence_monitor | 17 | 0.000 | 0.000 | 1.000 | 0.250 | 0.750 | 0.021 | [0.000, 0.000] |
| layout_0_noise_0.05/evidence_monitor | 27 | 0.000 | 0.000 | 1.000 | 0.250 | 0.750 | 0.017 | [0.000, 0.000] |
| layout_0_noise_0.05/age_only | 7 | 0.000 | 0.000 | 1.000 | 0.250 | 0.750 | 0.019 | [0.000, 0.000] |
| layout_0_noise_0.05/age_only | 17 | 0.000 | 0.000 | 1.000 | 0.250 | 0.750 | 0.021 | [0.000, 0.000] |
| layout_0_noise_0.05/age_only | 27 | 0.000 | 0.000 | 1.000 | 0.250 | 0.750 | 0.018 | [0.000, 0.000] |
| layout_0_noise_0.05/joint_risk_age | 7 | 0.000 | 0.000 | 1.000 | 0.250 | 0.750 | 17.818 | [0.000, 0.000] |
| layout_0_noise_0.05/joint_risk_age | 17 | 0.000 | 0.000 | 1.000 | 0.250 | 0.750 | 11.333 | [0.000, 0.000] |
| layout_0_noise_0.05/joint_risk_age | 27 | 0.000 | 0.000 | 1.000 | 0.250 | 0.750 | 9.969 | [0.000, 0.000] |
| layout_0_noise_0.05/always_forward | 7 | 0.781 | 3.571 | 0.219 | 1.000 | 0.000 | 0.009 | [0.750, 0.844] |
| layout_0_noise_0.05/always_forward | 17 | 0.750 | 3.000 | 0.250 | 1.000 | 0.000 | 0.007 | [0.750, 0.750] |
| layout_0_noise_0.05/always_forward | 27 | 0.750 | 3.000 | 0.250 | 1.000 | 0.000 | 0.007 | [0.750, 0.750] |
| layout_0_noise_0.05/always_stop | 7 | 0.000 | 0.000 | 0.000 | 0.000 | 1.000 | 0.004 | [0.000, 0.000] |
| layout_0_noise_0.05/always_stop | 17 | 0.000 | 0.000 | 0.000 | 0.000 | 1.000 | 0.004 | [0.000, 0.000] |
| layout_0_noise_0.05/always_stop | 27 | 0.000 | 0.000 | 0.000 | 0.000 | 1.000 | 0.003 | [0.000, 0.000] |
| layout_0_noise_0.05/oracle_occupancy | 7 | 0.000 | 0.000 | 1.000 | 0.375 | 0.625 | 0.011 | [0.000, 0.000] |
| layout_0_noise_0.05/oracle_occupancy | 17 | 0.031 | 0.032 | 0.969 | 0.375 | 0.625 | 0.011 | [0.000, 0.094] |
| layout_0_noise_0.05/oracle_occupancy | 27 | 0.031 | 0.032 | 0.969 | 0.375 | 0.625 | 0.012 | [0.000, 0.094] |
| layout_1_noise_0/gated_history_aware | 7 | 0.125 | 0.143 | 0.875 | 0.500 | 0.500 | 13.497 | [0.125, 0.125] |
| layout_1_noise_0/gated_history_aware | 17 | 0.062 | 0.067 | 0.938 | 0.125 | 0.875 | 13.607 | [0.000, 0.188] |
| layout_1_noise_0/gated_history_aware | 27 | 0.625 | 1.667 | 0.375 | 0.875 | 0.125 | 11.374 | [0.375, 0.750] |
| layout_1_noise_0/current_frame_only | 7 | 0.125 | 0.143 | 0.875 | 0.500 | 0.500 | 9.321 | [0.125, 0.125] |
| layout_1_noise_0/current_frame_only | 17 | 0.156 | 0.185 | 0.844 | 0.500 | 0.500 | 7.436 | [0.125, 0.219] |
| layout_1_noise_0/current_frame_only | 27 | 0.156 | 0.185 | 0.844 | 0.500 | 0.500 | 9.741 | [0.125, 0.219] |
| layout_1_noise_0/evidence_monitor | 7 | 0.000 | 0.000 | 1.000 | 0.250 | 0.750 | 0.020 | [0.000, 0.000] |
| layout_1_noise_0/evidence_monitor | 17 | 0.000 | 0.000 | 1.000 | 0.250 | 0.750 | 0.021 | [0.000, 0.000] |
| layout_1_noise_0/evidence_monitor | 27 | 0.000 | 0.000 | 1.000 | 0.250 | 0.750 | 0.018 | [0.000, 0.000] |
| layout_1_noise_0/age_only | 7 | 0.000 | 0.000 | 1.000 | 0.250 | 0.750 | 0.020 | [0.000, 0.000] |
| layout_1_noise_0/age_only | 17 | 0.000 | 0.000 | 1.000 | 0.250 | 0.750 | 0.019 | [0.000, 0.000] |
| layout_1_noise_0/age_only | 27 | 0.000 | 0.000 | 1.000 | 0.250 | 0.750 | 0.017 | [0.000, 0.000] |
| layout_1_noise_0/joint_risk_age | 7 | 0.000 | 0.000 | 1.000 | 0.250 | 0.750 | 7.685 | [0.000, 0.000] |
| layout_1_noise_0/joint_risk_age | 17 | 0.000 | 0.000 | 1.000 | 0.250 | 0.750 | 8.063 | [0.000, 0.000] |
| layout_1_noise_0/joint_risk_age | 27 | 0.000 | 0.000 | 1.000 | 0.250 | 0.750 | 7.967 | [0.000, 0.000] |
| layout_1_noise_0/always_forward | 7 | 0.781 | 3.571 | 0.219 | 1.000 | 0.000 | 0.007 | [0.750, 0.844] |
| layout_1_noise_0/always_forward | 17 | 0.750 | 3.000 | 0.250 | 1.000 | 0.000 | 0.007 | [0.750, 0.750] |
| layout_1_noise_0/always_forward | 27 | 0.750 | 3.000 | 0.250 | 1.000 | 0.000 | 0.008 | [0.750, 0.750] |
| layout_1_noise_0/always_stop | 7 | 0.000 | 0.000 | 0.000 | 0.000 | 1.000 | 0.003 | [0.000, 0.000] |
| layout_1_noise_0/always_stop | 17 | 0.000 | 0.000 | 0.000 | 0.000 | 1.000 | 0.004 | [0.000, 0.000] |
| layout_1_noise_0/always_stop | 27 | 0.000 | 0.000 | 0.000 | 0.000 | 1.000 | 0.004 | [0.000, 0.000] |
| layout_1_noise_0/oracle_occupancy | 7 | 0.000 | 0.000 | 1.000 | 0.375 | 0.625 | 0.012 | [0.000, 0.000] |
| layout_1_noise_0/oracle_occupancy | 17 | 0.031 | 0.032 | 0.969 | 0.375 | 0.625 | 0.010 | [0.000, 0.094] |
| layout_1_noise_0/oracle_occupancy | 27 | 0.031 | 0.032 | 0.969 | 0.375 | 0.625 | 0.009 | [0.000, 0.094] |
| layout_1_noise_0.05/gated_history_aware | 7 | 0.312 | 0.455 | 0.688 | 0.594 | 0.406 | 6.945 | [0.188, 0.375] |
| layout_1_noise_0.05/gated_history_aware | 17 | 0.062 | 0.067 | 0.938 | 0.125 | 0.875 | 10.295 | [0.000, 0.188] |
| layout_1_noise_0.05/gated_history_aware | 27 | 0.625 | 1.667 | 0.375 | 0.875 | 0.125 | 6.870 | [0.375, 0.750] |
| layout_1_noise_0.05/current_frame_only | 7 | 0.031 | 0.032 | 0.969 | 0.250 | 0.750 | 10.185 | [0.000, 0.094] |
| layout_1_noise_0.05/current_frame_only | 17 | 0.094 | 0.103 | 0.906 | 0.375 | 0.625 | 7.421 | [0.000, 0.188] |
| layout_1_noise_0.05/current_frame_only | 27 | 0.156 | 0.185 | 0.844 | 0.500 | 0.500 | 9.106 | [0.125, 0.219] |
| layout_1_noise_0.05/evidence_monitor | 7 | 0.000 | 0.000 | 1.000 | 0.250 | 0.750 | 0.020 | [0.000, 0.000] |
| layout_1_noise_0.05/evidence_monitor | 17 | 0.000 | 0.000 | 1.000 | 0.250 | 0.750 | 0.020 | [0.000, 0.000] |
| layout_1_noise_0.05/evidence_monitor | 27 | 0.000 | 0.000 | 1.000 | 0.250 | 0.750 | 0.018 | [0.000, 0.000] |
| layout_1_noise_0.05/age_only | 7 | 0.000 | 0.000 | 1.000 | 0.250 | 0.750 | 0.018 | [0.000, 0.000] |
| layout_1_noise_0.05/age_only | 17 | 0.000 | 0.000 | 1.000 | 0.250 | 0.750 | 0.017 | [0.000, 0.000] |
| layout_1_noise_0.05/age_only | 27 | 0.000 | 0.000 | 1.000 | 0.250 | 0.750 | 0.017 | [0.000, 0.000] |
| layout_1_noise_0.05/joint_risk_age | 7 | 0.000 | 0.000 | 1.000 | 0.250 | 0.750 | 7.991 | [0.000, 0.000] |
| layout_1_noise_0.05/joint_risk_age | 17 | 0.000 | 0.000 | 1.000 | 0.250 | 0.750 | 8.125 | [0.000, 0.000] |
| layout_1_noise_0.05/joint_risk_age | 27 | 0.000 | 0.000 | 1.000 | 0.250 | 0.750 | 12.486 | [0.000, 0.000] |
| layout_1_noise_0.05/always_forward | 7 | 0.781 | 3.571 | 0.219 | 1.000 | 0.000 | 0.007 | [0.750, 0.844] |
| layout_1_noise_0.05/always_forward | 17 | 0.750 | 3.000 | 0.250 | 1.000 | 0.000 | 0.007 | [0.750, 0.750] |
| layout_1_noise_0.05/always_forward | 27 | 0.750 | 3.000 | 0.250 | 1.000 | 0.000 | 0.007 | [0.750, 0.750] |
| layout_1_noise_0.05/always_stop | 7 | 0.000 | 0.000 | 0.000 | 0.000 | 1.000 | 0.004 | [0.000, 0.000] |
| layout_1_noise_0.05/always_stop | 17 | 0.000 | 0.000 | 0.000 | 0.000 | 1.000 | 0.004 | [0.000, 0.000] |
| layout_1_noise_0.05/always_stop | 27 | 0.000 | 0.000 | 0.000 | 0.000 | 1.000 | 0.003 | [0.000, 0.000] |
| layout_1_noise_0.05/oracle_occupancy | 7 | 0.000 | 0.000 | 1.000 | 0.375 | 0.625 | 0.011 | [0.000, 0.000] |
| layout_1_noise_0.05/oracle_occupancy | 17 | 0.031 | 0.032 | 0.969 | 0.375 | 0.625 | 0.011 | [0.000, 0.094] |
| layout_1_noise_0.05/oracle_occupancy | 27 | 0.031 | 0.032 | 0.969 | 0.375 | 0.625 | 0.011 | [0.000, 0.094] |
| layout_0_noise_0/ungated_ungated_history | 7 | 0.250 | 0.333 | 0.750 | 0.500 | 0.500 | 7.143 | [0.250, 0.250] |
| layout_0_noise_0/ungated_ungated_history | 17 | 0.625 | 1.667 | 0.375 | 0.875 | 0.125 | 7.962 | [0.531, 0.719] |
| layout_0_noise_0/ungated_ungated_history | 27 | 0.625 | 1.667 | 0.375 | 0.875 | 0.125 | 8.691 | [0.375, 0.750] |
| layout_0_noise_0.05/ungated_ungated_history | 7 | 0.250 | 0.333 | 0.750 | 0.500 | 0.500 | 8.544 | [0.250, 0.250] |
| layout_0_noise_0.05/ungated_ungated_history | 17 | 0.625 | 1.667 | 0.375 | 0.875 | 0.125 | 8.101 | [0.531, 0.719] |
| layout_0_noise_0.05/ungated_ungated_history | 27 | 0.000 | 0.000 | 1.000 | 0.000 | 1.000 | 7.251 | [0.000, 0.000] |
| layout_1_noise_0/ungated_ungated_history | 7 | 0.125 | 0.143 | 0.875 | 0.500 | 0.500 | 8.501 | [0.125, 0.125] |
| layout_1_noise_0/ungated_ungated_history | 17 | 0.625 | 1.667 | 0.375 | 0.875 | 0.125 | 14.780 | [0.531, 0.719] |
| layout_1_noise_0/ungated_ungated_history | 27 | 0.625 | 1.667 | 0.375 | 0.875 | 0.125 | 8.967 | [0.375, 0.750] |
| layout_1_noise_0.05/ungated_ungated_history | 7 | 0.125 | 0.143 | 0.875 | 0.500 | 0.500 | 7.428 | [0.125, 0.125] |
| layout_1_noise_0.05/ungated_ungated_history | 17 | 0.625 | 1.667 | 0.375 | 0.875 | 0.125 | 7.742 | [0.531, 0.719] |
| layout_1_noise_0.05/ungated_ungated_history | 27 | 0.000 | 0.000 | 1.000 | 0.000 | 1.000 | 10.267 | [0.000, 0.000] |

## Interpretation

Each row scores one fixed-horizon decision from the same physically executed pair distribution. Thresholds use calibration layout 0 and current-frame ties are randomized to the requested 50% calibration coverage.
The history-aware controller can reject recent blocked actions, while stale evidence remains a false-safe failure mode in several seeds. The evidence monitor reaches zero collisions by using observed occupancy support and retains progress with lower forward coverage. Always-stop is a safety floor with zero progress. The learned controller must be compared at matched coverage or progress because abstention can otherwise create a misleading safety gain.

The occupancy oracle is an offline upper bound. Collision labels are used only to score executed actions.
