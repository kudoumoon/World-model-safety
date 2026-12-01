# v3.9 bidirectional event-window surgery safety sufficiency closure

This stage tests whether the hidden-state difference is linked to both action-conditioned risk and decoded future behavior.

**Stage decision: No-Go for the current v3 sufficiency claim.** The diagnostic is reproducible across three seeds, but the evidence chains are not synchronized strongly enough to support action-conditioned safety sufficiency.

## Three evidence chains

| chain | mean | seed values |
|---|---:|---|
| risk separation | 0.166923 | [0.32473815605044365, 0.00010054465383291245, 0.17593008885160089] |
| future separation | 0.009253 | [0.021366844161093468, 0.00015550479679404816, 0.00623578217891918] |
| risk/future Spearman | 0.863 | [0.8512635710514838, 0.7901871928972238, 0.9471959296862468] |
| action selectivity | 0.001553 | [0.0020752144901052816, 2.0922316480209702e-05, 0.0025630007176005165] |
| right future gap | 0.007700 | [0.019291629670988186, 0.00013458248031383846, 0.003672781461318664] |
| risk action selectivity | 0.166823 | [0.3244419489055872, 9.866058826446533e-05, 0.17592811351642013] |
| current-only gap | 0.000000 | [0.0, 0.0, 0.0] |

## Fixed-coverage risk checks

| condition | AUROC | FSR at 50% coverage |
|---|---:|---:|
| original | 0.825 | 0.307 |
| evidence ablation | 0.585 | 0.417 |
| event masking | 0.792 | 0.323 |
| input replacement | 0.792 | 0.323 |
| direct hidden replacement | 0.500 | 0.500 |
| random hidden | 0.495 | 0.495 |

## Intervention checks

| intervention | risk gap after | future gap after |
|---|---:|---:|
| evidence direction ablation | 0.000016 | 0.000628 |
| temporal event masking | 0.153020 | 0.006680 |
| matched-history replacement | 0.153020 | 0.006680 |
| bidirectional event swap | 0.095792 | 0.004471 |
| norm-preserving randomization | 0.198600 | 0.262667 |

## Interpretation

The future summary used in this stage is `swept_occupancy`. Risk/future Spearman remains 0.863. Bidirectional ±1 event swapping changes hidden norm by only 0.00043 relative, so the intervention is not explained by scale. Direction ablation reduces the risk gap strongly, while event masking and bidirectional swap retain most of the risk separation. This indicates that the safety evidence is distributed across recurrent context rather than isolated in one event timestep. Norm-preserving randomization produces a larger unstructured change. Direct hidden replacement reaches zero separation by construction and remains a sanity check. The experiment does not establish a safety guarantee or generalize from the toy world to a large video world model.

The next stage should make evidence age an explicit runtime variable and compare risk-only, age-triggered abstention, and joint risk-plus-evidence policies at matched progress. This targets the stale false-safe failure revealed by the multi-step rollout.
