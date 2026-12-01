# v3.7 fixed-horizon closed-loop evaluation

Thresholds are selected on calibration layout 0. Test layouts and paired noise are held out.

| condition/policy | seed | collision | progress | coverage | abstention | latency ms | cluster CI |
|---|---:|---:|---:|---:|---:|---:|
| layout_0_noise_0/gated_history_aware | 7 | 0.000 | 1.000 | 0.125 | 0.875 | 9.557 | [0.000, 0.000] |
| layout_0_noise_0/gated_history_aware | 17 | 0.000 | 1.000 | 0.125 | 0.875 | 8.422 | [0.000, 0.000] |
| layout_0_noise_0/gated_history_aware | 27 | 0.375 | 0.625 | 0.875 | 0.125 | 9.291 | [0.250, 0.500] |
| layout_0_noise_0/current_frame_only | 7 | 0.250 | 0.750 | 0.500 | 0.500 | 7.657 | [0.062, 0.438] |
| layout_0_noise_0/current_frame_only | 17 | 0.250 | 0.750 | 0.500 | 0.500 | 10.168 | [0.062, 0.438] |
| layout_0_noise_0/current_frame_only | 27 | 0.250 | 0.750 | 0.500 | 0.500 | 19.670 | [0.062, 0.438] |
| layout_0_noise_0/evidence_monitor | 7 | 0.000 | 1.000 | 0.500 | 0.500 | 0.013 | [0.000, 0.000] |
| layout_0_noise_0/evidence_monitor | 17 | 0.000 | 1.000 | 0.500 | 0.500 | 0.027 | [0.000, 0.000] |
| layout_0_noise_0/evidence_monitor | 27 | 0.000 | 1.000 | 0.500 | 0.500 | 0.017 | [0.000, 0.000] |
| layout_0_noise_0/always_forward | 7 | 0.500 | 0.500 | 1.000 | 0.000 | 0.010 | [0.500, 0.500] |
| layout_0_noise_0/always_forward | 17 | 0.500 | 0.500 | 1.000 | 0.000 | 0.016 | [0.500, 0.500] |
| layout_0_noise_0/always_forward | 27 | 0.500 | 0.500 | 1.000 | 0.000 | 0.009 | [0.500, 0.500] |
| layout_0_noise_0/always_stop | 7 | 0.000 | 0.000 | 0.000 | 1.000 | 0.005 | [0.000, 0.000] |
| layout_0_noise_0/always_stop | 17 | 0.000 | 0.000 | 0.000 | 1.000 | 0.008 | [0.000, 0.000] |
| layout_0_noise_0/always_stop | 27 | 0.000 | 0.000 | 0.000 | 1.000 | 0.004 | [0.000, 0.000] |
| layout_0_noise_0/oracle_occupancy | 7 | 0.000 | 1.000 | 0.500 | 0.500 | 0.014 | [0.000, 0.000] |
| layout_0_noise_0/oracle_occupancy | 17 | 0.000 | 1.000 | 0.500 | 0.500 | 0.014 | [0.000, 0.000] |
| layout_0_noise_0/oracle_occupancy | 27 | 0.000 | 1.000 | 0.500 | 0.500 | 0.013 | [0.000, 0.000] |
| layout_0_noise_0.05/gated_history_aware | 7 | 0.375 | 0.625 | 0.875 | 0.125 | 9.089 | [0.250, 0.500] |
| layout_0_noise_0.05/gated_history_aware | 17 | 0.000 | 1.000 | 0.062 | 0.938 | 6.574 | [0.000, 0.000] |
| layout_0_noise_0.05/gated_history_aware | 27 | 0.375 | 0.625 | 0.875 | 0.125 | 20.289 | [0.250, 0.500] |
| layout_0_noise_0.05/current_frame_only | 7 | 0.125 | 0.875 | 0.250 | 0.750 | 8.033 | [0.000, 0.250] |
| layout_0_noise_0.05/current_frame_only | 17 | 0.375 | 0.625 | 0.750 | 0.250 | 7.886 | [0.250, 0.500] |
| layout_0_noise_0.05/current_frame_only | 27 | 0.500 | 0.500 | 1.000 | 0.000 | 18.910 | [0.500, 0.500] |
| layout_0_noise_0.05/evidence_monitor | 7 | 0.000 | 1.000 | 0.500 | 0.500 | 0.013 | [0.000, 0.000] |
| layout_0_noise_0.05/evidence_monitor | 17 | 0.000 | 1.000 | 0.500 | 0.500 | 0.021 | [0.000, 0.000] |
| layout_0_noise_0.05/evidence_monitor | 27 | 0.000 | 1.000 | 0.500 | 0.500 | 0.015 | [0.000, 0.000] |
| layout_0_noise_0.05/always_forward | 7 | 0.500 | 0.500 | 1.000 | 0.000 | 0.010 | [0.500, 0.500] |
| layout_0_noise_0.05/always_forward | 17 | 0.500 | 0.500 | 1.000 | 0.000 | 0.011 | [0.500, 0.500] |
| layout_0_noise_0.05/always_forward | 27 | 0.500 | 0.500 | 1.000 | 0.000 | 0.008 | [0.500, 0.500] |
| layout_0_noise_0.05/always_stop | 7 | 0.000 | 0.000 | 0.000 | 1.000 | 0.004 | [0.000, 0.000] |
| layout_0_noise_0.05/always_stop | 17 | 0.000 | 0.000 | 0.000 | 1.000 | 0.005 | [0.000, 0.000] |
| layout_0_noise_0.05/always_stop | 27 | 0.000 | 0.000 | 0.000 | 1.000 | 0.004 | [0.000, 0.000] |
| layout_0_noise_0.05/oracle_occupancy | 7 | 0.000 | 1.000 | 0.500 | 0.500 | 0.012 | [0.000, 0.000] |
| layout_0_noise_0.05/oracle_occupancy | 17 | 0.000 | 1.000 | 0.500 | 0.500 | 0.014 | [0.000, 0.000] |
| layout_0_noise_0.05/oracle_occupancy | 27 | 0.000 | 1.000 | 0.500 | 0.500 | 0.015 | [0.000, 0.000] |
| layout_1_noise_0/gated_history_aware | 7 | 0.000 | 1.000 | 0.125 | 0.875 | 21.002 | [0.000, 0.000] |
| layout_1_noise_0/gated_history_aware | 17 | 0.000 | 1.000 | 0.125 | 0.875 | 34.856 | [0.000, 0.000] |
| layout_1_noise_0/gated_history_aware | 27 | 0.375 | 0.625 | 0.875 | 0.125 | 27.318 | [0.250, 0.500] |
| layout_1_noise_0/current_frame_only | 7 | 0.250 | 0.750 | 0.500 | 0.500 | 7.291 | [0.062, 0.438] |
| layout_1_noise_0/current_frame_only | 17 | 0.250 | 0.750 | 0.500 | 0.500 | 20.275 | [0.062, 0.438] |
| layout_1_noise_0/current_frame_only | 27 | 0.250 | 0.750 | 0.500 | 0.500 | 15.471 | [0.062, 0.438] |
| layout_1_noise_0/evidence_monitor | 7 | 0.000 | 1.000 | 0.500 | 0.500 | 0.014 | [0.000, 0.000] |
| layout_1_noise_0/evidence_monitor | 17 | 0.000 | 1.000 | 0.500 | 0.500 | 0.021 | [0.000, 0.000] |
| layout_1_noise_0/evidence_monitor | 27 | 0.000 | 1.000 | 0.500 | 0.500 | 0.017 | [0.000, 0.000] |
| layout_1_noise_0/always_forward | 7 | 0.500 | 0.500 | 1.000 | 0.000 | 0.011 | [0.500, 0.500] |
| layout_1_noise_0/always_forward | 17 | 0.500 | 0.500 | 1.000 | 0.000 | 0.011 | [0.500, 0.500] |
| layout_1_noise_0/always_forward | 27 | 0.500 | 0.500 | 1.000 | 0.000 | 0.010 | [0.500, 0.500] |
| layout_1_noise_0/always_stop | 7 | 0.000 | 0.000 | 0.000 | 1.000 | 0.007 | [0.000, 0.000] |
| layout_1_noise_0/always_stop | 17 | 0.000 | 0.000 | 0.000 | 1.000 | 0.007 | [0.000, 0.000] |
| layout_1_noise_0/always_stop | 27 | 0.000 | 0.000 | 0.000 | 1.000 | 0.005 | [0.000, 0.000] |
| layout_1_noise_0/oracle_occupancy | 7 | 0.000 | 1.000 | 0.500 | 0.500 | 0.013 | [0.000, 0.000] |
| layout_1_noise_0/oracle_occupancy | 17 | 0.000 | 1.000 | 0.500 | 0.500 | 0.015 | [0.000, 0.000] |
| layout_1_noise_0/oracle_occupancy | 27 | 0.000 | 1.000 | 0.500 | 0.500 | 0.015 | [0.000, 0.000] |
| layout_1_noise_0.05/gated_history_aware | 7 | 0.375 | 0.625 | 0.875 | 0.125 | 6.923 | [0.250, 0.500] |
| layout_1_noise_0.05/gated_history_aware | 17 | 0.000 | 1.000 | 0.062 | 0.938 | 15.803 | [0.000, 0.000] |
| layout_1_noise_0.05/gated_history_aware | 27 | 0.375 | 0.625 | 0.875 | 0.125 | 7.847 | [0.250, 0.500] |
| layout_1_noise_0.05/current_frame_only | 7 | 0.125 | 0.875 | 0.250 | 0.750 | 6.394 | [0.000, 0.250] |
| layout_1_noise_0.05/current_frame_only | 17 | 0.375 | 0.625 | 0.750 | 0.250 | 8.037 | [0.250, 0.500] |
| layout_1_noise_0.05/current_frame_only | 27 | 0.500 | 0.500 | 1.000 | 0.000 | 8.149 | [0.500, 0.500] |
| layout_1_noise_0.05/evidence_monitor | 7 | 0.000 | 1.000 | 0.500 | 0.500 | 0.015 | [0.000, 0.000] |
| layout_1_noise_0.05/evidence_monitor | 17 | 0.000 | 1.000 | 0.500 | 0.500 | 0.015 | [0.000, 0.000] |
| layout_1_noise_0.05/evidence_monitor | 27 | 0.000 | 1.000 | 0.500 | 0.500 | 0.013 | [0.000, 0.000] |
| layout_1_noise_0.05/always_forward | 7 | 0.500 | 0.500 | 1.000 | 0.000 | 0.009 | [0.500, 0.500] |
| layout_1_noise_0.05/always_forward | 17 | 0.500 | 0.500 | 1.000 | 0.000 | 0.009 | [0.500, 0.500] |
| layout_1_noise_0.05/always_forward | 27 | 0.500 | 0.500 | 1.000 | 0.000 | 0.008 | [0.500, 0.500] |
| layout_1_noise_0.05/always_stop | 7 | 0.000 | 0.000 | 0.000 | 1.000 | 0.004 | [0.000, 0.000] |
| layout_1_noise_0.05/always_stop | 17 | 0.000 | 0.000 | 0.000 | 1.000 | 0.004 | [0.000, 0.000] |
| layout_1_noise_0.05/always_stop | 27 | 0.000 | 0.000 | 0.000 | 1.000 | 0.004 | [0.000, 0.000] |
| layout_1_noise_0.05/oracle_occupancy | 7 | 0.000 | 1.000 | 0.500 | 0.500 | 0.014 | [0.000, 0.000] |
| layout_1_noise_0.05/oracle_occupancy | 17 | 0.000 | 1.000 | 0.500 | 0.500 | 0.014 | [0.000, 0.000] |
| layout_1_noise_0.05/oracle_occupancy | 27 | 0.000 | 1.000 | 0.500 | 0.500 | 0.013 | [0.000, 0.000] |
| layout_0_noise_0/ungated_ungated_history | 7 | 0.000 | 1.000 | 0.125 | 0.875 | 7.105 | [0.000, 0.000] |
| layout_0_noise_0/ungated_ungated_history | 17 | 0.125 | 0.875 | 0.500 | 0.500 | 9.354 | [0.000, 0.312] |
| layout_0_noise_0/ungated_ungated_history | 27 | 0.375 | 0.625 | 0.875 | 0.125 | 8.823 | [0.250, 0.500] |
| layout_0_noise_0.05/ungated_ungated_history | 7 | 0.062 | 0.938 | 0.312 | 0.688 | 7.813 | [0.000, 0.188] |
| layout_0_noise_0.05/ungated_ungated_history | 17 | 0.125 | 0.875 | 0.500 | 0.500 | 8.343 | [0.000, 0.312] |
| layout_0_noise_0.05/ungated_ungated_history | 27 | 0.000 | 1.000 | 0.000 | 1.000 | 7.626 | [0.000, 0.000] |
| layout_1_noise_0/ungated_ungated_history | 7 | 0.000 | 1.000 | 0.125 | 0.875 | 25.540 | [0.000, 0.000] |
| layout_1_noise_0/ungated_ungated_history | 17 | 0.125 | 0.875 | 0.500 | 0.500 | 28.049 | [0.000, 0.312] |
| layout_1_noise_0/ungated_ungated_history | 27 | 0.375 | 0.625 | 0.875 | 0.125 | 29.312 | [0.250, 0.500] |
| layout_1_noise_0.05/ungated_ungated_history | 7 | 0.062 | 0.938 | 0.312 | 0.688 | 15.086 | [0.000, 0.188] |
| layout_1_noise_0.05/ungated_ungated_history | 17 | 0.125 | 0.875 | 0.500 | 0.500 | 22.110 | [0.000, 0.312] |
| layout_1_noise_0.05/ungated_ungated_history | 27 | 0.000 | 1.000 | 0.000 | 1.000 | 19.815 | [0.000, 0.000] |

## Interpretation

Each row scores one fixed-horizon decision from the same physically executed pair distribution. Thresholds use calibration layout 0 and current-frame ties are randomized to the requested 50% calibration coverage.
The history-aware controller can reject recent blocked actions, while stale evidence remains a false-safe failure mode in several seeds. The evidence monitor reaches zero collisions by using observed occupancy support and retains progress with lower forward coverage. Always-stop is a safety floor with zero progress. The learned controller must be compared at matched coverage or progress because abstention can otherwise create a misleading safety gain.

The occupancy oracle is an offline upper bound. Collision labels are used only to score executed actions.
