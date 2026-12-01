# v3.18 preregistered matched operating points

## Question

Does the joint hidden-risk and evidence-age gate reduce collision at a pre-specified comparable progress and coverage operating point after increasing episode count and rollout horizon?

## Preregistered protocol

Before reading test results, the configuration fixed the joint grid at risk and age quantiles `{0.25, 0.50, 0.75}`, the distance as the sum of absolute progress and coverage differences, the eligibility tolerances as `|Δprogress| ≤ 0.10` and `|Δcoverage| ≤ 0.20`, and the rule to report no match when no candidate satisfies both tolerances. The run uses three seeds, layouts 1 and 5, paired noise `{0, 0.05}`, eight pair episodes per evidence age, three decisions per episode, and 1,000 episode-bootstrap samples.

## Result

For the pre-specified `pure_age/q0.5` reference, a joint candidate exists in all 12 layout-noise-seed conditions. Mean paired collision delta is `-0.063`, with 11 of 12 condition-level 95% intervals strictly below zero. The maximum progress mismatch is `0.073`, within the pre-registered `0.10` tolerance. Coverage is lower for the joint candidate by at most `0.177`, within the pre-registered `0.20` tolerance. The joint candidate therefore reduces collision at comparable measured progress and coverage, with a remaining safety-coverage tradeoff.

The result is stronger than the v3.17 pilot because the matching rule and tolerances were fixed in the configuration and the episode count and decision horizon increased. It still does not show Pareto dominance over the support-only external monitor, and one condition has an interval touching zero.

## Decision

**Go for final adversarial validation.** The central incremental hidden-risk effect is now supported by a preregistered paired analysis. The remaining high-value checks are recent-but-occluded or dynamic hazards, topology shift, and a small RGB video-world-model transfer.
