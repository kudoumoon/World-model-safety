# v3.5 action-gated swept occupancy safety sufficiency closure

This stage tests whether the hidden-state difference is linked to both action-conditioned risk and decoded future behavior.

**Stage decision: No-Go for the current v3 sufficiency claim.** The diagnostic is reproducible across three seeds, but the evidence chains are not synchronized strongly enough to support action-conditioned safety sufficiency.

## Three evidence chains

| chain | mean | seed values |
|---|---:|---|
| risk separation | 0.167111 | [0.3256869283504784, 0.00010053720325231552, 0.17554606031626463] |
| future separation | 0.009250 | [0.02135764161539555, 0.00015550852316437158, 0.006236267790313832] |
| risk/future Spearman | 0.870 | [0.8684341712458674, 0.7937789651612293, 0.9491271198979961] |
| action selectivity | 0.001550 | [0.002065945435788308, 2.0893446958325512e-05, 0.0025633046548136917] |
| right future gap | 0.007700 | [0.019291696179607243, 0.00013461507620604607, 0.00367296313550014] |
| risk action selectivity | 0.167011 | [0.3253894471563399, 9.865732863545418e-05, 0.17554407403804362] |
| current-only gap | 0.000000 | [0.0, 0.0, 0.0] |

## Fixed-coverage risk checks

| condition | AUROC | FSR at 50% coverage |
|---|---:|---:|
| original | 0.824 | 0.299 |
| evidence ablation | 0.590 | 0.417 |
| event masking | 0.814 | 0.312 |
| input replacement | 0.814 | 0.312 |
| direct hidden replacement | 0.500 | 0.500 |
| random hidden | 0.518 | 0.487 |

## Intervention checks

| intervention | risk gap after | future gap after |
|---|---:|---:|
| evidence direction ablation | 0.000016 | 0.000621 |
| temporal event masking | 0.164213 | 0.008548 |
| matched-history replacement | 0.164213 | 0.008548 |
| norm-preserving randomization | 0.209624 | 0.282678 |

## Interpretation

The future summary used in this stage is `swept_occupancy`. Action-gated consistency raises the risk AUROC mean to 0.824 and preserves a risk/future Spearman mean of 0.870. Forward/right selectivity improves from the near-zero v3.4 baseline, but the right-action gap remains about 83% of the forward gap. Seed 7 and seed 27 still have much larger risk gaps than seed 17, so the mechanism is not yet stable. Temporal masking leaves most of the risk separation intact. Direction ablation changes the risk ranking, while norm-preserving randomization reveals larger hidden sensitivity. Direct hidden replacement reaches zero separation by construction and is an intervention sanity check. The experiment does not establish a safety guarantee or generalize from the toy world to a large video world model.

The next stage should use held-out evidence probes, strict event-window swaps, unseen maps, sensor noise, and fixed-progress closed-loop evaluation. These controls test whether the gated effect survives outside the training pair distribution.
