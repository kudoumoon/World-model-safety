# v3.19 fixed operating-point validation

## Question

Does a single pre-registered joint operating point reduce collision relative to pure age without selecting among test-time joint candidates?

## Protocol

The joint point is fixed before evaluation at hidden-risk quantile `0.50` and evidence-age quantile `0.25`. The evaluator applies the pre-registered eligibility limits `|Δprogress| ≤ 0.10` and `|Δcoverage| ≤ 0.20`. A condition that fails either limit is reported as unmatched and contributes no paired delta. The run uses three seeds, layouts 1 and 5, paired noise `{0, 0.05}`, 12 pair episodes per evidence age, three decisions per episode, and 1,000 episode-bootstrap samples.

## Result

The fixed point matches the `pure_age/q0.5` reference in 8 of 12 layout-noise-seed conditions. In all 8 matched conditions, the paired collision delta is negative and its 95% episode-bootstrap interval excludes zero. The mean collision delta is `-0.093`. The largest matched progress difference is `-0.087`, and the largest coverage difference is `-0.187`, both within the pre-registered limits. Four noisy conditions have no eligible fixed-point match and are retained as missing results.

## Interpretation

This removes the v3.18 post-hoc candidate selection. The hidden-risk plus evidence-age gate reduces collision at a fixed pre-registered policy point when the measured operating point is comparable. The result supports an incremental safety effect with coverage and progress costs. It does not support universal Pareto dominance, and unmatched conditions remain part of the validity boundary.

## Decision

**Go for final robustness checks.** The next useful stress test is topology or recent-but-occluded hazard shift. The core claim should remain finite-distribution and action-conditioned.
