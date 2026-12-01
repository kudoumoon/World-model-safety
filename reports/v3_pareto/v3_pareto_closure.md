# v3.14 matched operating-point policy comparison

## Question

Does adding learned hidden-state risk to an evidence-age trigger reduce closed-loop collision at comparable coverage and task progress?

## Protocol

Risk-only, age-only, and joint risk-plus-age policies use the same physically executed pairs. Risk-only sweeps calibrated history-risk coverage `{0.25, 0.50, 0.75}`. Age-only sweeps evidence-age quantiles `{0.25, 0.50, 0.75}`. Joint policies sweep both values. The pilot uses three seeds, layouts 1 and 5, paired noise `{0, 0.05}`, four evidence ages, two decisions per episode, and episode-cluster bootstrap intervals.

## Result

Age-only and joint policies produce the same operating point across the tested grid. They reach zero measured collision with task progress 1.0 and forward coverage 0.25 on the reported conditions. Risk-only policies retain higher forward coverage on several conditions, but their collision rate rises under the orientation-shift layout and paired noise. The joint policy does not show an incremental collision or progress improvement over age-only in this pilot.

## Interpretation

The matched operating-point experiment prevents a zero-collision claim from being attributed to always stopping. It also exposes a limitation of the current model and environment. The external evidence-age trigger explains the observed safety gain by itself, so the experiment does not yet establish complementary value from learned hidden risk. This is a required negative control for the proposed mechanism.

## Decision

**Go with a narrowed mechanism hypothesis.** The next experiment must create cases where evidence is recent but the learned action-conditioned future risk is wrong or uncertain, then test whether a joint policy improves the age-only Pareto frontier. Dynamic or occluded events and action-local future summaries are required before claiming a complementary hidden-state intervention.
