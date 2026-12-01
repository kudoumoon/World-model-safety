# v3.16 action-local future divergence

## Question

Does future divergence between blocked and free histories concentrate on the candidate action whose swept corridor contains the hidden obstacle?

## Protocol

The frozen gated world model is evaluated on layouts 1 and 5, three seeds, paired noise `{0, 0.05}`, four evidence ages, and 16 pair episodes per age. For each pair, the decoder predicts future summaries for forward, right, left, and backward candidates from the same hidden state. The reported gaps compare blocked and free histories for each candidate action while holding the current frame and history fixed.

## Result

Forward gaps are consistently positive, but they are not reliably larger than all irrelevant-action gaps. Across the 12 conditions, mean forward gap is 0.00749, right gap is 0.00592, left gap is 0.00674, and backward gap is 0.00728. The forward-minus-right difference is positive, while backward is comparable and sometimes larger. Seed 17 has near-zero gaps across all actions.

## Interpretation

The future chain currently supports a risk-linked decoded change, but not a strong action-locality claim. The decoder or recurrent state may spread a safety-history difference across candidate futures. The idea should therefore use action-locality as a falsifiable strengthening condition rather than as an established result.

## Decision

**Go with a narrowed future criterion.** The next stage should compare candidate-specific collision summaries against an irrelevant-action patch and increase pair episodes before making a causal future-locality claim.
