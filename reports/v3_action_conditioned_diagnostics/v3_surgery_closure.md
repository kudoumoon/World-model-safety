# v3.2 action-conditioned future training safety sufficiency closure

This stage tests whether the hidden-state difference is linked to both action-conditioned risk and decoded future behavior.

**Stage decision: No-Go for the current v3 sufficiency claim.** The diagnostic is reproducible across three seeds, but the evidence chains are not synchronized strongly enough to support action-conditioned safety sufficiency.

## Three evidence chains

| chain | mean | seed values |
|---|---:|---|
| risk separation | 0.000016 | [3.3404212445020676e-05, 4.740431904792786e-06, 8.937902748584747e-06] |
| future separation | 0.000026 | [6.249684111025999e-05, 6.541714750341043e-06, 7.865422318786841e-06] |
| risk/future Spearman | -0.302 | [-0.5417400162049808, -0.01983875878317183, -0.3454371710213927] |
| action selectivity | 0.000000 | [9.493715822372906e-07, 7.084532427370505e-08, -3.5139781928705816e-07] |
| risk action selectivity | 0.000012 | [2.35619954764843e-05, 4.1709281504154205e-06, 8.6161307990551e-06] |
| current-only gap | 0.000000 | [0.0, 0.0, 0.0] |

## Fixed-coverage risk checks

| condition | AUROC | FSR at 50% coverage |
|---|---:|---:|
| original | 0.757 | 0.357 |
| evidence ablation | 0.575 | 0.451 |
| event masking | 0.736 | 0.367 |
| input replacement | 0.736 | 0.367 |
| direct hidden replacement | 0.500 | 0.500 |
| random hidden | 0.505 | 0.500 |

## Intervention checks

| intervention | risk gap after | future gap after |
|---|---:|---:|
| evidence direction ablation | 0.000000 | 0.000001 |
| temporal event masking | 0.000014 | 0.000023 |
| matched-history replacement | 0.000014 | 0.000023 |
| norm-preserving randomization | 0.017857 | 0.023930 |

## Interpretation

The action-conditioned RGB fine-tuning preserves history-dependent risk ranking, but future separation is smaller and its cross-pair Spearman correlation is unstable or negative across seeds. Forward and right candidate futures remain almost equally separated, so the RGB objective did not recover action selectivity. Temporal masking leaves most of the risk separation intact. Direction ablation changes the risk ranking, while norm-preserving randomization causes a larger unstructured change. Direct hidden replacement reaches zero separation by construction and is an intervention sanity check. The current stage uses a decoded RGB proxy for future divergence. It does not establish a safety guarantee or generalize from the toy world to a large video world model.

The next stage should supervise a collision-relevant swept-occupancy future summary directly and test held-out maps with several actions. This targets future-risk synchronization and action selectivity before introducing a more ambitious latent-state claim.
