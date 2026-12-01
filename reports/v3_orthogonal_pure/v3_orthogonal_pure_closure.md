# v3.16 pure-risk orthogonal policy comparison

## Question

After equalizing the fallback behavior, does the hidden-risk gate add safety beyond evidence age alone?

## Protocol

The `risk_only` rows now use `pure_risk` internally. They forward only when the hidden risk head accepts forward and stop otherwise. `pure_age`, `support_only`, and `joint_pure` also stop on rejection. All policies share the same pairs, layouts, noise, and two-step horizon. The run uses three seeds, layouts 1 and 5, four evidence ages, four pair episodes per age, and 500 episode bootstrap samples.

## Result

On layout 5 without noise at `q=0.5`, pure-age collision is 0.25 for each seed. Joint collision is 0.062, 0.125, and 0.062, with lower or equal progress. Pure-risk collision is 0.266, 0.375, and 0.281. On layout 1 without noise, joint collision is 0.062, 0.125, and 0.062 while pure-age collision remains 0.25. The support-only policy reaches zero collision at progress 0.25 and coverage 0.25 in these conditions.

The joint policy therefore removes some recent-evidence false-safe actions relative to pure age, while it usually abstains more often. The current table contains policy-specific bootstrap intervals but does not yet report a paired delta interval at a nearest matched progress and coverage point.

## Decision

**Go with paired operating-point analysis.** The hidden-risk gate has a plausible incremental signal after fallback equalization, but a claim of Pareto improvement requires paired episode bootstrap deltas and larger samples. The support-only policy remains an external upper bound.
