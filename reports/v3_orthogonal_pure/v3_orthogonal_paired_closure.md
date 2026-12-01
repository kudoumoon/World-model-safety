# v3.17 paired nearest-operating-point analysis

## Question

Does joint hidden-risk and evidence-age gating reduce collision relative to pure age when the two policies are compared on the same episodes and at the nearest observed progress and coverage point?

## Protocol

For every layout, noise level, seed, and pure-age quantile, the evaluator selects the joint policy row minimizing the absolute progress and coverage mismatch. It then computes collision and progress differences on the same episode identifiers and uses episode-cluster bootstrap with 500 resamples. The pure-risk, pure-age, support-only, and joint-pure policies all stop when their acceptance condition fails.

## Result

For the `pure_age/q0.5` reference, the selected joint policy reduces collision in all 12 layout-noise-seed conditions. The paired collision delta averages `-0.095` across these conditions. For seed 7 without noise, the delta is `-0.125` with 95% interval `[-0.188, -0.063]` and matched task progress. For seed 17, the delta is `-0.062` with interval `[-0.109, -0.016]`, accompanied by a progress decrease of `-0.062`. For seed 27 under layout 1 and noise 0.05, the delta is `-0.156` with interval `[-0.219, -0.094]`, accompanied by progress decrease of `-0.125`.

The selected joint coverage is generally lower than pure-age coverage, so the evidence supports a safety-coverage tradeoff and, in several conditions, a progress tradeoff. It does not support a blanket Pareto-dominance claim.

## Interpretation

The paired analysis shows that hidden risk can remove recent-evidence false-safe actions after fallback behavior is equalized. The support-only policy still reaches zero collision at a lower coverage and remains a strong external reference. This is the first version with a direct episode-paired estimate of the incremental hidden-risk effect.

## Decision

**Go for a larger, more adversarial validation.** Increase episode counts, add recent-but-occluded or dynamic hazards, and test whether the paired collision reduction persists at a pre-registered progress tolerance.
