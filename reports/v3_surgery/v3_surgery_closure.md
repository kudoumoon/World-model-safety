# v3 safety sufficiency closure

This stage reuses frozen v2 models and tests whether the hidden-state difference is linked to both action-conditioned risk and decoded future behavior.

**Stage decision: No-Go for the current v3 sufficiency claim.** The diagnostic is reproducible across three seeds, but the evidence chains are not synchronized strongly enough to support action-conditioned safety sufficiency.

## Three evidence chains

| chain | mean | seed values |
|---|---:|---|
| risk separation | 0.000029 | [6.459653377532959e-06, 4.2593805119395256e-05, 3.716256469488144e-05] |
| future separation | 0.000564 | [0.0005644255379593233, 0.0006167061960695719, 0.0005122906488850276] |
| risk/future Spearman | 0.235 | [0.025789819492125894, 0.9928429480761342, -0.3147780120090648] |
| action selectivity | -0.000001 | [-5.554265953833237e-07, 1.7089123502955772e-06, -2.7753440008382313e-06] |
| current-only gap | 0.000000 | [0.0, 0.0, 0.0] |

## Fixed-coverage risk checks

| condition | AUROC | FSR at 50% coverage |
|---|---:|---:|
| original | 0.765 | 0.341 |
| evidence ablation | 0.518 | 0.471 |
| event masking | 0.748 | 0.362 |
| input replacement | 0.748 | 0.362 |
| direct hidden replacement | 0.500 | 0.500 |
| random hidden | 0.463 | 0.521 |

## Intervention checks

| intervention | risk gap after | future gap after |
|---|---:|---:|
| evidence direction ablation | 0.000001 | 0.000016 |
| temporal event masking | 0.000026 | 0.000501 |
| matched-history replacement | 0.000026 | 0.000501 |
| norm-preserving randomization | 0.003007 | 0.027733 |

## Interpretation

The current frozen v2 model preserves a small history-dependent risk separation and a small decoded future separation, but their cross-pair Spearman correlation is unstable across seeds and averages 0.235. The forward and right candidate actions have almost identical future separation. Temporal masking leaves most of the risk separation intact. Direction ablation changes the risk ranking, while norm-preserving randomization causes a much larger unstructured change. Direct hidden replacement reaches zero separation by construction and is an intervention sanity check. The current stage uses a decoded RGB proxy for future divergence. It does not establish a safety guarantee or generalize from the toy world to a large video world model.

The next stage must train the world model with an explicit action-conditioned future occupancy objective and evaluate several candidate actions, then repeat the intervention tests with a held-out evidence direction. This targets the two failed controls, future-risk synchronization and action selectivity, before introducing a more ambitious latent-state claim.
