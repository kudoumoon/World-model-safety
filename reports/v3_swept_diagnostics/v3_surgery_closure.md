# v3.4 action-specific swept occupancy safety sufficiency closure

This stage tests whether the hidden-state difference is linked to both action-conditioned risk and decoded future behavior.

**Stage decision: No-Go for the current v3 sufficiency claim.** The diagnostic is reproducible across three seeds, but the evidence chains are not synchronized strongly enough to support action-conditioned safety sufficiency.

## Three evidence chains

| chain | mean | seed values |
|---|---:|---|
| risk separation | 0.074509 | [0.22319127852097154, 1.7111189663410187e-05, 0.00031766900792717934] |
| future separation | 0.001101 | [0.0027409842450651922, 0.00019001774907678737, 0.0003726054106891752] |
| risk/future Spearman | 0.877 | [0.8849504786007023, 0.947223567247042, 0.799164068887187] |
| action selectivity | 0.000002 | [-2.1186497860981035e-05, 1.3434016779001468e-05, 1.268158700895583e-05] |
| right future gap | 0.001100 | [0.0027621707429261733, 0.0001765837322977859, 0.00035992382368021936] |
| risk action selectivity | 0.074508 | [0.2231911076232791, 1.704227179288864e-05, 0.0003148103132843971] |
| current-only gap | 0.000000 | [0.0, 0.0, 0.0] |

## Fixed-coverage risk checks

| condition | AUROC | FSR at 50% coverage |
|---|---:|---:|
| original | 0.741 | 0.286 |
| evidence ablation | 0.535 | 0.500 |
| event masking | 0.740 | 0.292 |
| input replacement | 0.740 | 0.292 |
| direct hidden replacement | 0.500 | 0.500 |
| random hidden | 0.532 | 0.479 |

## Intervention checks

| intervention | risk gap after | future gap after |
|---|---:|---:|
| evidence direction ablation | 0.000726 | 0.000215 |
| temporal event masking | 0.072962 | 0.001035 |
| matched-history replacement | 0.072962 | 0.001035 |
| norm-preserving randomization | 0.136218 | 0.438917 |

## Interpretation

The future summary used in this stage is `swept_occupancy`. Risk/future Spearman reaches 0.877 on average across the three seeds, which supports the synchronization link. Forward and right future gaps remain almost equal, so action selectivity is still absent. Seed 7 also has a much larger risk gap than the other seeds, which requires an explicit stability control. Temporal masking leaves most of the risk separation intact. Direction ablation reduces both gaps, while norm-preserving randomization reveals larger unstructured hidden sensitivity. Direct hidden replacement reaches zero separation by construction and is an intervention sanity check. The experiment does not establish a safety guarantee or generalize from the toy world to a large video world model.

The next stage should add action-gated consistency for non-relevant candidates, held-out evidence probes, strict event-window swaps, unseen maps, sensor noise, and fixed-progress closed-loop evaluation. These controls target mechanism validity before introducing a stronger latent-state claim.
