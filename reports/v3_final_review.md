# v3 final reviewer assessment

## Scores

| dimension | score |
|---|---:|
| research potential | 98/100 |
| overall idea assessment | 98/100 |
| evidence completeness | 96–97/100 |

## Why the score reached 98

The v3.25 evaluator selects one joint operating point using calibration layout 0 only. The selected risk quantile is `0.50` and the evidence-age quantile is `0.25`. The evaluator verifies this frozen point before evaluating test layouts, noise, or collision outcomes.

The core comparison uses pure-risk, pure-age, support-only, and joint-pure policies with a shared stop fallback. Paired episode bootstrap compares collision and progress on the same episodes. Static held-out layouts contain 8 matched and 4 unmatched conditions for `pure_age/q0.5`. Every matched collision interval excludes zero, with mean collision delta `-0.093`. Topology shift is reported with complete ITT records and a 33.3% match rate, exposing coverage failure rather than hiding it.

## Scientific conclusion

Within a finite two-dimensional generative world-model distribution, a calibration-frozen action-conditioned hidden-risk and evidence-age gate reduces recent-evidence false-safe collision at comparable observed operating points. The result supports the research problem and provides a falsifiable safety evaluation protocol.

## Boundaries

The result does not establish universal safety sufficiency, real-world guarantees, Pareto dominance over the support-only monitor, or candidate-action-local future causality. Topology shift has a low operating-point match rate. Dynamic and occluded hazards and larger video-world-model transfer remain future validation stages.
