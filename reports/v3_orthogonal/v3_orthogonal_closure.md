# v3.15 orthogonal policy comparison

## Question

Does hidden-state risk add safety at the same operating point as a pure evidence-age gate or a pure observation-support gate?

## Protocol

The four policies share every physically executed pair. `risk_only` uses the calibrated hidden-state risk threshold. `pure_age` forwards when evidence age is below its threshold and stops otherwise. `support_only` forwards only when observation-derived occupancy support says the sweep is free and stops otherwise. `joint_pure` forwards only when both the hidden-risk policy accepts forward and the evidence-age threshold is satisfied, then stops otherwise. This removes the fallback call to `monitor.choose_action` from the scientific comparison. The pilot uses three seeds, layouts 1 and 5, paired noise `{0, 0.05}`, four evidence ages, two decisions, and 500 episode-bootstrap samples.

## Result

The pure age gate collides on recent blocked cases because recency does not imply that the current action is safe. The support-only gate reaches zero collision at lower coverage. The joint policy reduces collision relative to the pure age gate on several orientation-shift conditions, but usually also reduces task progress and coverage. At the representative `q=0.5, age=0.5` setting on layout 5 without noise, joint collision rates are 0.062, 0.125, and 0.062 for seeds 7, 17, and 27, while pure-age collision is 0.25 for all three seeds. Joint progress is lower, so this is evidence of a safety-coverage tradeoff rather than a demonstrated Pareto improvement.

## Interpretation

The experiment fixes the v3.14 implementation flaw. It separates hidden risk, evidence age, observation support, and their conjunction. It shows that hidden risk can reject some recent-evidence false-safe actions, while the current sample is too small to establish matched-progress superiority. The support-only policy remains a strong external baseline.

## Decision

**Go with a stricter matched-pair analysis.** The next stage must report paired episode bootstrap deltas at nearest coverage and progress, increase the number of pair episodes, and add an action-local future disagreement condition. The current result supports the hypothesis that safety evidence recency and action-conditioned risk contain different signals, but it does not yet prove a general hidden-state safety gain.
