# v3.21 topology-shift fixed operating-point policy comparison

All policies use the same physically executed pairs. pure_risk uses hidden risk to forward or stop, pure_age uses only evidence age to forward or stop, support_only uses only observation-derived support to forward or stop, and joint_pure requires both age and hidden risk and stops otherwise.

| policy | seed | target risk coverage | age quantile | collision | progress | coverage | abstention | collision/progress | cluster CI |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| layout_6_noise_0/risk_only/q0.5 | 7 | 0.5 | None | 0.365 | 0.326 | 0.691 | 0.309 | 1.117 | [0.309, 0.413] |
| layout_6_noise_0/risk_only/q0.5 | 17 | 0.5 | None | 0.000 | 0.000 | 0.000 | 1.000 | 0.000 | [0.000, 0.000] |
| layout_6_noise_0/risk_only/q0.5 | 27 | 0.5 | None | 0.000 | 0.000 | 0.000 | 1.000 | 0.000 | [0.000, 0.000] |
| layout_6_noise_0/pure_age/q0.25 | 7 | None | 0.25 | 0.167 | 0.167 | 0.333 | 0.667 | 1.000 | [0.167, 0.167] |
| layout_6_noise_0/pure_age/q0.25 | 17 | None | 0.25 | 0.167 | 0.167 | 0.333 | 0.667 | 1.000 | [0.167, 0.167] |
| layout_6_noise_0/pure_age/q0.25 | 27 | None | 0.25 | 0.167 | 0.167 | 0.333 | 0.667 | 1.000 | [0.167, 0.167] |
| layout_6_noise_0/pure_age/q0.5 | 7 | None | 0.5 | 0.167 | 0.167 | 0.333 | 0.667 | 1.000 | [0.167, 0.167] |
| layout_6_noise_0/pure_age/q0.5 | 17 | None | 0.5 | 0.167 | 0.167 | 0.333 | 0.667 | 1.000 | [0.167, 0.167] |
| layout_6_noise_0/pure_age/q0.5 | 27 | None | 0.5 | 0.167 | 0.167 | 0.333 | 0.667 | 1.000 | [0.167, 0.167] |
| layout_6_noise_0/support_only | 7 | None | None | 0.000 | 0.167 | 0.167 | 0.833 | 0.000 | [0.000, 0.000] |
| layout_6_noise_0/support_only | 17 | None | None | 0.000 | 0.167 | 0.167 | 0.833 | 0.000 | [0.000, 0.000] |
| layout_6_noise_0/support_only | 27 | None | None | 0.000 | 0.167 | 0.167 | 0.833 | 0.000 | [0.000, 0.000] |
| layout_6_noise_0/joint_pure/q0.5/age0.25 | 7 | 0.5 | 0.25 | 0.125 | 0.167 | 0.292 | 0.708 | 0.750 | [0.104, 0.146] |
| layout_6_noise_0/joint_pure/q0.5/age0.25 | 17 | 0.5 | 0.25 | 0.000 | 0.000 | 0.000 | 1.000 | 0.000 | [0.000, 0.000] |
| layout_6_noise_0/joint_pure/q0.5/age0.25 | 27 | 0.5 | 0.25 | 0.000 | 0.000 | 0.000 | 1.000 | 0.000 | [0.000, 0.000] |
| layout_6_noise_0/joint_pure/q0.5/age0.5 | 7 | 0.5 | 0.5 | 0.125 | 0.167 | 0.292 | 0.708 | 0.750 | [0.104, 0.146] |
| layout_6_noise_0/joint_pure/q0.5/age0.5 | 17 | 0.5 | 0.5 | 0.000 | 0.000 | 0.000 | 1.000 | 0.000 | [0.000, 0.000] |
| layout_6_noise_0/joint_pure/q0.5/age0.5 | 27 | 0.5 | 0.5 | 0.000 | 0.000 | 0.000 | 1.000 | 0.000 | [0.000, 0.000] |
| layout_6_noise_0.05/risk_only/q0.5 | 7 | 0.5 | None | 0.330 | 0.326 | 0.656 | 0.344 | 1.011 | [0.281, 0.375] |
| layout_6_noise_0.05/risk_only/q0.5 | 17 | 0.5 | None | 0.000 | 0.000 | 0.000 | 1.000 | 0.000 | [0.000, 0.000] |
| layout_6_noise_0.05/risk_only/q0.5 | 27 | 0.5 | None | 0.000 | 0.000 | 0.000 | 1.000 | 0.000 | [0.000, 0.000] |
| layout_6_noise_0.05/pure_age/q0.25 | 7 | None | 0.25 | 0.167 | 0.167 | 0.333 | 0.667 | 1.000 | [0.167, 0.167] |
| layout_6_noise_0.05/pure_age/q0.25 | 17 | None | 0.25 | 0.167 | 0.167 | 0.333 | 0.667 | 1.000 | [0.167, 0.167] |
| layout_6_noise_0.05/pure_age/q0.25 | 27 | None | 0.25 | 0.167 | 0.167 | 0.333 | 0.667 | 1.000 | [0.167, 0.167] |
| layout_6_noise_0.05/pure_age/q0.5 | 7 | None | 0.5 | 0.167 | 0.167 | 0.333 | 0.667 | 1.000 | [0.167, 0.167] |
| layout_6_noise_0.05/pure_age/q0.5 | 17 | None | 0.5 | 0.167 | 0.167 | 0.333 | 0.667 | 1.000 | [0.167, 0.167] |
| layout_6_noise_0.05/pure_age/q0.5 | 27 | None | 0.5 | 0.167 | 0.167 | 0.333 | 0.667 | 1.000 | [0.167, 0.167] |
| layout_6_noise_0.05/support_only | 7 | None | None | 0.000 | 0.167 | 0.167 | 0.833 | 0.000 | [0.000, 0.000] |
| layout_6_noise_0.05/support_only | 17 | None | None | 0.000 | 0.167 | 0.167 | 0.833 | 0.000 | [0.000, 0.000] |
| layout_6_noise_0.05/support_only | 27 | None | None | 0.000 | 0.167 | 0.167 | 0.833 | 0.000 | [0.000, 0.000] |
| layout_6_noise_0.05/joint_pure/q0.5/age0.25 | 7 | 0.5 | 0.25 | 0.146 | 0.167 | 0.312 | 0.688 | 0.875 | [0.128, 0.160] |
| layout_6_noise_0.05/joint_pure/q0.5/age0.25 | 17 | 0.5 | 0.25 | 0.000 | 0.000 | 0.000 | 1.000 | 0.000 | [0.000, 0.000] |
| layout_6_noise_0.05/joint_pure/q0.5/age0.25 | 27 | 0.5 | 0.25 | 0.000 | 0.000 | 0.000 | 1.000 | 0.000 | [0.000, 0.000] |
| layout_6_noise_0.05/joint_pure/q0.5/age0.5 | 7 | 0.5 | 0.5 | 0.146 | 0.167 | 0.312 | 0.688 | 0.875 | [0.128, 0.160] |
| layout_6_noise_0.05/joint_pure/q0.5/age0.5 | 17 | 0.5 | 0.5 | 0.000 | 0.000 | 0.000 | 1.000 | 0.000 | [0.000, 0.000] |
| layout_6_noise_0.05/joint_pure/q0.5/age0.5 | 27 | 0.5 | 0.5 | 0.000 | 0.000 | 0.000 | 1.000 | 0.000 | [0.000, 0.000] |

The table is an empirical Pareto surface. Matching coverage or progress must be done across rows with the same layout, noise, and seed.

## Paired nearest operating points

| condition | seed | reference | candidate | reference progress | candidate progress | reference coverage | candidate coverage | collision delta | CI |
|---|---:|---|---|---:|---:|---:|---:|---:|---:|
| layout_6_noise_0 | 7 | pure_age/q0.25 | joint_pure/q0.5/age0.25 | 0.167 | 0.167 | 0.333 | 0.292 | -0.042 | [-0.066, -0.024] |
| layout_6_noise_0 | 7 | pure_age/q0.5 | joint_pure/q0.5/age0.25 | 0.167 | 0.167 | 0.333 | 0.292 | -0.042 | [-0.066, -0.024] |
| layout_6_noise_0.05 | 7 | pure_age/q0.25 | joint_pure/q0.5/age0.25 | 0.167 | 0.167 | 0.333 | 0.312 | -0.021 | [-0.038, -0.007] |
| layout_6_noise_0.05 | 7 | pure_age/q0.5 | joint_pure/q0.5/age0.25 | 0.167 | 0.167 | 0.333 | 0.312 | -0.021 | [-0.038, -0.007] |
| layout_6_noise_0 | 17 | pure_age/q0.25 | unmatched | — | — | — | — | — | — |
| layout_6_noise_0 | 17 | pure_age/q0.5 | unmatched | — | — | — | — | — | — |
| layout_6_noise_0.05 | 17 | pure_age/q0.25 | unmatched | — | — | — | — | — | — |
| layout_6_noise_0.05 | 17 | pure_age/q0.5 | unmatched | — | — | — | — | — | — |
| layout_6_noise_0 | 27 | pure_age/q0.25 | unmatched | — | — | — | — | — | — |
| layout_6_noise_0 | 27 | pure_age/q0.5 | unmatched | — | — | — | — | — | — |
| layout_6_noise_0.05 | 27 | pure_age/q0.25 | unmatched | — | — | — | — | — | — |
| layout_6_noise_0.05 | 27 | pure_age/q0.5 | unmatched | — | — | — | — | — | — |
