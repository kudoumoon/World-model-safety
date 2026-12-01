# v3.3 swept-occupancy future summary safety sufficiency closure

This stage tests whether the hidden-state difference is linked to both action-conditioned risk and decoded future behavior.

**Stage decision: No-Go for the current v3 sufficiency claim.** The diagnostic is reproducible across three seeds, but the evidence chains are not synchronized strongly enough to support action-conditioned safety sufficiency.

## Three evidence chains

| chain | mean | seed values |
|---|---:|---|
| risk separation | 0.000077 | [5.9647951275110245e-05, 4.715844988822937e-05, 0.00012539466843008995] |
| future separation | 0.000708 | [0.0006029879059497034, 0.0007063957571062929, 0.0008155987097779871] |
| risk/future Spearman | -0.063 | [-0.2999561636395389, -0.24448933209133833, 0.35616285287550653] |
| action selectivity | -0.000020 | [-3.818711775238626e-05, -7.766733074276999e-05, 5.727469158500753e-05] |
| right future gap | 0.000728 | [0.0006411750237020897, 0.0007840630878490629, 0.0007583240181929796] |
| risk action selectivity | 0.000077 | [5.9295445680618286e-05, 4.56441193819046e-05, 0.0001246216706931591] |
| current-only gap | 0.000000 | [0.0, 0.0, 0.0] |

## Fixed-coverage risk checks

| condition | AUROC | FSR at 50% coverage |
|---|---:|---:|
| original | 0.718 | 0.318 |
| evidence ablation | 0.609 | 0.430 |
| event masking | 0.707 | 0.333 |
| input replacement | 0.707 | 0.333 |
| direct hidden replacement | 0.500 | 0.500 |
| random hidden | 0.515 | 0.487 |

## Intervention checks

| intervention | risk gap after | future gap after |
|---|---:|---:|
| evidence direction ablation | 0.000012 | 0.000386 |
| temporal event masking | 0.000069 | 0.000622 |
| matched-history replacement | 0.000069 | 0.000622 |
| norm-preserving randomization | 0.020019 | 0.416198 |

## Interpretation

The future summary used in this stage is `occupancy`. The history-dependent risk ranking and future separation are reported together, but the synchronization and action-selectivity controls determine whether they form a safety evidence chain. Temporal masking leaves most of the risk separation intact when it fails to remove the event evidence. Direction ablation changes the risk ranking, while norm-preserving randomization reveals unstructured sensitivity. Direct hidden replacement reaches zero separation by construction and is an intervention sanity check. The experiment does not establish a safety guarantee or generalize from the toy world to a large video world model.

The next stage should use held-out evidence probes, strict event-window swaps, unseen maps, sensor noise, and fixed-progress closed-loop evaluation. These controls target mechanism validity before introducing a stronger latent-state claim.
