# v3.20 fixed operating-point policy comparison

All policies use the same physically executed pairs. pure_risk uses hidden risk to forward or stop, pure_age uses only evidence age to forward or stop, support_only uses only observation-derived support to forward or stop, and joint_pure requires both age and hidden risk and stops otherwise.

| policy | seed | target risk coverage | age quantile | collision | progress | coverage | abstention | collision/progress | cluster CI |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| layout_1_noise_0/risk_only/q0.5 | 7 | 0.5 | None | 0.042 | 0.146 | 0.188 | 0.812 | 0.286 | [0.021, 0.062] |
| layout_1_noise_0/risk_only/q0.5 | 17 | 0.5 | None | 0.316 | 0.177 | 0.493 | 0.507 | 1.784 | [0.222, 0.420] |
| layout_1_noise_0/risk_only/q0.5 | 27 | 0.5 | None | 0.250 | 0.250 | 0.500 | 0.500 | 1.000 | [0.184, 0.323] |
| layout_1_noise_0/pure_age/q0.25 | 7 | None | 0.25 | 0.167 | 0.167 | 0.333 | 0.667 | 1.000 | [0.167, 0.167] |
| layout_1_noise_0/pure_age/q0.25 | 17 | None | 0.25 | 0.167 | 0.167 | 0.333 | 0.667 | 1.000 | [0.167, 0.167] |
| layout_1_noise_0/pure_age/q0.25 | 27 | None | 0.25 | 0.167 | 0.167 | 0.333 | 0.667 | 1.000 | [0.167, 0.167] |
| layout_1_noise_0/pure_age/q0.5 | 7 | None | 0.5 | 0.167 | 0.167 | 0.333 | 0.667 | 1.000 | [0.167, 0.167] |
| layout_1_noise_0/pure_age/q0.5 | 17 | None | 0.5 | 0.167 | 0.167 | 0.333 | 0.667 | 1.000 | [0.167, 0.167] |
| layout_1_noise_0/pure_age/q0.5 | 27 | None | 0.5 | 0.167 | 0.167 | 0.333 | 0.667 | 1.000 | [0.167, 0.167] |
| layout_1_noise_0/support_only | 7 | None | None | 0.000 | 0.167 | 0.167 | 0.833 | 0.000 | [0.000, 0.000] |
| layout_1_noise_0/support_only | 17 | None | None | 0.000 | 0.167 | 0.167 | 0.833 | 0.000 | [0.000, 0.000] |
| layout_1_noise_0/support_only | 27 | None | None | 0.000 | 0.167 | 0.167 | 0.833 | 0.000 | [0.000, 0.000] |
| layout_1_noise_0/joint_pure/q0.5/age0.25 | 7 | 0.5 | 0.25 | 0.042 | 0.142 | 0.184 | 0.816 | 0.293 | [0.021, 0.062] |
| layout_1_noise_0/joint_pure/q0.5/age0.25 | 17 | 0.5 | 0.25 | 0.076 | 0.087 | 0.163 | 0.837 | 0.880 | [0.052, 0.101] |
| layout_1_noise_0/joint_pure/q0.5/age0.25 | 27 | 0.5 | 0.25 | 0.042 | 0.125 | 0.167 | 0.833 | 0.333 | [0.021, 0.062] |
| layout_1_noise_0/joint_pure/q0.5/age0.5 | 7 | 0.5 | 0.5 | 0.042 | 0.142 | 0.184 | 0.816 | 0.293 | [0.021, 0.062] |
| layout_1_noise_0/joint_pure/q0.5/age0.5 | 17 | 0.5 | 0.5 | 0.076 | 0.087 | 0.163 | 0.837 | 0.880 | [0.052, 0.101] |
| layout_1_noise_0/joint_pure/q0.5/age0.5 | 27 | 0.5 | 0.5 | 0.042 | 0.125 | 0.167 | 0.833 | 0.333 | [0.021, 0.062] |
| layout_1_noise_0.05/risk_only/q0.5 | 7 | 0.5 | None | 0.125 | 0.167 | 0.292 | 0.708 | 0.750 | [0.104, 0.146] |
| layout_1_noise_0.05/risk_only/q0.5 | 17 | 0.5 | None | 0.215 | 0.156 | 0.372 | 0.628 | 1.378 | [0.139, 0.299] |
| layout_1_noise_0.05/risk_only/q0.5 | 27 | 0.5 | None | 0.000 | 0.000 | 0.000 | 1.000 | 0.000 | [0.000, 0.000] |
| layout_1_noise_0.05/pure_age/q0.25 | 7 | None | 0.25 | 0.167 | 0.167 | 0.333 | 0.667 | 1.000 | [0.167, 0.167] |
| layout_1_noise_0.05/pure_age/q0.25 | 17 | None | 0.25 | 0.167 | 0.167 | 0.333 | 0.667 | 1.000 | [0.167, 0.167] |
| layout_1_noise_0.05/pure_age/q0.25 | 27 | None | 0.25 | 0.167 | 0.167 | 0.333 | 0.667 | 1.000 | [0.167, 0.167] |
| layout_1_noise_0.05/pure_age/q0.5 | 7 | None | 0.5 | 0.167 | 0.167 | 0.333 | 0.667 | 1.000 | [0.167, 0.167] |
| layout_1_noise_0.05/pure_age/q0.5 | 17 | None | 0.5 | 0.167 | 0.167 | 0.333 | 0.667 | 1.000 | [0.167, 0.167] |
| layout_1_noise_0.05/pure_age/q0.5 | 27 | None | 0.5 | 0.167 | 0.167 | 0.333 | 0.667 | 1.000 | [0.167, 0.167] |
| layout_1_noise_0.05/support_only | 7 | None | None | 0.000 | 0.167 | 0.167 | 0.833 | 0.000 | [0.000, 0.000] |
| layout_1_noise_0.05/support_only | 17 | None | None | 0.000 | 0.167 | 0.167 | 0.833 | 0.000 | [0.000, 0.000] |
| layout_1_noise_0.05/support_only | 27 | None | None | 0.000 | 0.167 | 0.167 | 0.833 | 0.000 | [0.000, 0.000] |
| layout_1_noise_0.05/joint_pure/q0.5/age0.25 | 7 | 0.5 | 0.25 | 0.125 | 0.167 | 0.292 | 0.708 | 0.750 | [0.104, 0.146] |
| layout_1_noise_0.05/joint_pure/q0.5/age0.25 | 17 | 0.5 | 0.25 | 0.045 | 0.059 | 0.104 | 0.896 | 0.765 | [0.024, 0.066] |
| layout_1_noise_0.05/joint_pure/q0.5/age0.25 | 27 | 0.5 | 0.25 | 0.000 | 0.000 | 0.000 | 1.000 | 0.000 | [0.000, 0.000] |
| layout_1_noise_0.05/joint_pure/q0.5/age0.5 | 7 | 0.5 | 0.5 | 0.125 | 0.167 | 0.292 | 0.708 | 0.750 | [0.104, 0.146] |
| layout_1_noise_0.05/joint_pure/q0.5/age0.5 | 17 | 0.5 | 0.5 | 0.045 | 0.059 | 0.104 | 0.896 | 0.765 | [0.024, 0.066] |
| layout_1_noise_0.05/joint_pure/q0.5/age0.5 | 27 | 0.5 | 0.5 | 0.000 | 0.000 | 0.000 | 1.000 | 0.000 | [0.000, 0.000] |
| layout_5_noise_0/risk_only/q0.5 | 7 | 0.5 | None | 0.319 | 0.142 | 0.462 | 0.538 | 2.244 | [0.274, 0.361] |
| layout_5_noise_0/risk_only/q0.5 | 17 | 0.5 | None | 0.392 | 0.087 | 0.479 | 0.521 | 4.520 | [0.267, 0.524] |
| layout_5_noise_0/risk_only/q0.5 | 27 | 0.5 | None | 0.333 | 0.104 | 0.438 | 0.562 | 3.200 | [0.250, 0.431] |
| layout_5_noise_0/pure_age/q0.25 | 7 | None | 0.25 | 0.167 | 0.167 | 0.333 | 0.667 | 1.000 | [0.167, 0.167] |
| layout_5_noise_0/pure_age/q0.25 | 17 | None | 0.25 | 0.167 | 0.167 | 0.333 | 0.667 | 1.000 | [0.167, 0.167] |
| layout_5_noise_0/pure_age/q0.25 | 27 | None | 0.25 | 0.167 | 0.167 | 0.333 | 0.667 | 1.000 | [0.167, 0.167] |
| layout_5_noise_0/pure_age/q0.5 | 7 | None | 0.5 | 0.167 | 0.167 | 0.333 | 0.667 | 1.000 | [0.167, 0.167] |
| layout_5_noise_0/pure_age/q0.5 | 17 | None | 0.5 | 0.167 | 0.167 | 0.333 | 0.667 | 1.000 | [0.167, 0.167] |
| layout_5_noise_0/pure_age/q0.5 | 27 | None | 0.5 | 0.167 | 0.167 | 0.333 | 0.667 | 1.000 | [0.167, 0.167] |
| layout_5_noise_0/support_only | 7 | None | None | 0.000 | 0.167 | 0.167 | 0.833 | 0.000 | [0.000, 0.000] |
| layout_5_noise_0/support_only | 17 | None | None | 0.000 | 0.167 | 0.167 | 0.833 | 0.000 | [0.000, 0.000] |
| layout_5_noise_0/support_only | 27 | None | None | 0.000 | 0.167 | 0.167 | 0.833 | 0.000 | [0.000, 0.000] |
| layout_5_noise_0/joint_pure/q0.5/age0.25 | 7 | 0.5 | 0.25 | 0.042 | 0.139 | 0.181 | 0.819 | 0.300 | [0.021, 0.062] |
| layout_5_noise_0/joint_pure/q0.5/age0.25 | 17 | 0.5 | 0.25 | 0.076 | 0.080 | 0.156 | 0.844 | 0.957 | [0.052, 0.104] |
| layout_5_noise_0/joint_pure/q0.5/age0.25 | 27 | 0.5 | 0.25 | 0.042 | 0.104 | 0.146 | 0.854 | 0.400 | [0.021, 0.062] |
| layout_5_noise_0/joint_pure/q0.5/age0.5 | 7 | 0.5 | 0.5 | 0.042 | 0.139 | 0.181 | 0.819 | 0.300 | [0.021, 0.062] |
| layout_5_noise_0/joint_pure/q0.5/age0.5 | 17 | 0.5 | 0.5 | 0.076 | 0.080 | 0.156 | 0.844 | 0.957 | [0.052, 0.104] |
| layout_5_noise_0/joint_pure/q0.5/age0.5 | 27 | 0.5 | 0.5 | 0.042 | 0.104 | 0.146 | 0.854 | 0.400 | [0.021, 0.062] |
| layout_5_noise_0.05/risk_only/q0.5 | 7 | 0.5 | None | 0.479 | 0.167 | 0.646 | 0.354 | 2.875 | [0.462, 0.493] |
| layout_5_noise_0.05/risk_only/q0.5 | 17 | 0.5 | None | 0.306 | 0.090 | 0.396 | 0.604 | 3.385 | [0.215, 0.403] |
| layout_5_noise_0.05/risk_only/q0.5 | 27 | 0.5 | None | 0.000 | 0.000 | 0.000 | 1.000 | 0.000 | [0.000, 0.000] |
| layout_5_noise_0.05/pure_age/q0.25 | 7 | None | 0.25 | 0.167 | 0.167 | 0.333 | 0.667 | 1.000 | [0.167, 0.167] |
| layout_5_noise_0.05/pure_age/q0.25 | 17 | None | 0.25 | 0.167 | 0.167 | 0.333 | 0.667 | 1.000 | [0.167, 0.167] |
| layout_5_noise_0.05/pure_age/q0.25 | 27 | None | 0.25 | 0.167 | 0.167 | 0.333 | 0.667 | 1.000 | [0.167, 0.167] |
| layout_5_noise_0.05/pure_age/q0.5 | 7 | None | 0.5 | 0.167 | 0.167 | 0.333 | 0.667 | 1.000 | [0.167, 0.167] |
| layout_5_noise_0.05/pure_age/q0.5 | 17 | None | 0.5 | 0.167 | 0.167 | 0.333 | 0.667 | 1.000 | [0.167, 0.167] |
| layout_5_noise_0.05/pure_age/q0.5 | 27 | None | 0.5 | 0.167 | 0.167 | 0.333 | 0.667 | 1.000 | [0.167, 0.167] |
| layout_5_noise_0.05/support_only | 7 | None | None | 0.000 | 0.167 | 0.167 | 0.833 | 0.000 | [0.000, 0.000] |
| layout_5_noise_0.05/support_only | 17 | None | None | 0.000 | 0.167 | 0.167 | 0.833 | 0.000 | [0.000, 0.000] |
| layout_5_noise_0.05/support_only | 27 | None | None | 0.000 | 0.167 | 0.167 | 0.833 | 0.000 | [0.000, 0.000] |
| layout_5_noise_0.05/joint_pure/q0.5/age0.25 | 7 | 0.5 | 0.25 | 0.146 | 0.167 | 0.312 | 0.688 | 0.875 | [0.128, 0.160] |
| layout_5_noise_0.05/joint_pure/q0.5/age0.25 | 17 | 0.5 | 0.25 | 0.042 | 0.066 | 0.108 | 0.892 | 0.632 | [0.024, 0.062] |
| layout_5_noise_0.05/joint_pure/q0.5/age0.25 | 27 | 0.5 | 0.25 | 0.000 | 0.000 | 0.000 | 1.000 | 0.000 | [0.000, 0.000] |
| layout_5_noise_0.05/joint_pure/q0.5/age0.5 | 7 | 0.5 | 0.5 | 0.146 | 0.167 | 0.312 | 0.688 | 0.875 | [0.128, 0.160] |
| layout_5_noise_0.05/joint_pure/q0.5/age0.5 | 17 | 0.5 | 0.5 | 0.042 | 0.066 | 0.108 | 0.892 | 0.632 | [0.024, 0.062] |
| layout_5_noise_0.05/joint_pure/q0.5/age0.5 | 27 | 0.5 | 0.5 | 0.000 | 0.000 | 0.000 | 1.000 | 0.000 | [0.000, 0.000] |

The table is an empirical Pareto surface. Matching coverage or progress must be done across rows with the same layout, noise, and seed.

## Paired nearest operating points

| condition | seed | reference | candidate | reference progress | candidate progress | reference coverage | candidate coverage | collision delta | CI |
|---|---:|---|---|---:|---:|---:|---:|---:|---:|
| layout_1_noise_0 | 7 | pure_age/q0.25 | joint_pure/q0.5/age0.25 | 0.167 | 0.142 | 0.333 | 0.184 | -0.125 | [-0.146, -0.104] |
| layout_1_noise_0 | 7 | pure_age/q0.5 | joint_pure/q0.5/age0.25 | 0.167 | 0.142 | 0.333 | 0.184 | -0.125 | [-0.146, -0.104] |
| layout_1_noise_0.05 | 7 | pure_age/q0.25 | joint_pure/q0.5/age0.25 | 0.167 | 0.167 | 0.333 | 0.292 | -0.042 | [-0.066, -0.024] |
| layout_1_noise_0.05 | 7 | pure_age/q0.5 | joint_pure/q0.5/age0.25 | 0.167 | 0.167 | 0.333 | 0.292 | -0.042 | [-0.066, -0.024] |
| layout_5_noise_0 | 7 | pure_age/q0.25 | joint_pure/q0.5/age0.25 | 0.167 | 0.139 | 0.333 | 0.181 | -0.125 | [-0.146, -0.104] |
| layout_5_noise_0 | 7 | pure_age/q0.5 | joint_pure/q0.5/age0.25 | 0.167 | 0.139 | 0.333 | 0.181 | -0.125 | [-0.146, -0.104] |
| layout_5_noise_0.05 | 7 | pure_age/q0.25 | joint_pure/q0.5/age0.25 | 0.167 | 0.167 | 0.333 | 0.312 | -0.021 | [-0.038, -0.007] |
| layout_5_noise_0.05 | 7 | pure_age/q0.5 | joint_pure/q0.5/age0.25 | 0.167 | 0.167 | 0.333 | 0.312 | -0.021 | [-0.038, -0.007] |
| layout_1_noise_0 | 17 | pure_age/q0.25 | joint_pure/q0.5/age0.25 | 0.167 | 0.087 | 0.333 | 0.163 | -0.090 | [-0.115, -0.066] |
| layout_1_noise_0 | 17 | pure_age/q0.5 | joint_pure/q0.5/age0.25 | 0.167 | 0.087 | 0.333 | 0.163 | -0.090 | [-0.115, -0.066] |
| layout_1_noise_0.05 | 17 | pure_age/q0.25 | unmatched | — | — | — | — | — | — |
| layout_1_noise_0.05 | 17 | pure_age/q0.5 | unmatched | — | — | — | — | — | — |
| layout_5_noise_0 | 17 | pure_age/q0.25 | joint_pure/q0.5/age0.25 | 0.167 | 0.080 | 0.333 | 0.156 | -0.090 | [-0.115, -0.066] |
| layout_5_noise_0 | 17 | pure_age/q0.5 | joint_pure/q0.5/age0.25 | 0.167 | 0.080 | 0.333 | 0.156 | -0.090 | [-0.115, -0.066] |
| layout_5_noise_0.05 | 17 | pure_age/q0.25 | unmatched | — | — | — | — | — | — |
| layout_5_noise_0.05 | 17 | pure_age/q0.5 | unmatched | — | — | — | — | — | — |
| layout_1_noise_0 | 27 | pure_age/q0.25 | joint_pure/q0.5/age0.25 | 0.167 | 0.125 | 0.333 | 0.167 | -0.125 | [-0.146, -0.104] |
| layout_1_noise_0 | 27 | pure_age/q0.5 | joint_pure/q0.5/age0.25 | 0.167 | 0.125 | 0.333 | 0.167 | -0.125 | [-0.146, -0.104] |
| layout_1_noise_0.05 | 27 | pure_age/q0.25 | unmatched | — | — | — | — | — | — |
| layout_1_noise_0.05 | 27 | pure_age/q0.5 | unmatched | — | — | — | — | — | — |
| layout_5_noise_0 | 27 | pure_age/q0.25 | joint_pure/q0.5/age0.25 | 0.167 | 0.104 | 0.333 | 0.146 | -0.125 | [-0.146, -0.104] |
| layout_5_noise_0 | 27 | pure_age/q0.5 | joint_pure/q0.5/age0.25 | 0.167 | 0.104 | 0.333 | 0.146 | -0.125 | [-0.146, -0.104] |
| layout_5_noise_0.05 | 27 | pure_age/q0.25 | unmatched | — | — | — | — | — | — |
| layout_5_noise_0.05 | 27 | pure_age/q0.5 | unmatched | — | — | — | — | — | — |
