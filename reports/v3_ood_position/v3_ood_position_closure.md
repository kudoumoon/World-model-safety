# v3.11 position-shift evaluation

## Question

Does the action-conditioned safety-evidence signal survive a change in the absolute decision position while the blocked and free current views remain pixel-matched?

## Protocol

The evidence direction is calibrated with the frozen gated world-model checkpoints on layout 0. Evaluation uses held-out layout variants 3 and 4, three model seeds `{7, 17, 27}`, stale dwell values `{0, 14, 28, 42}`, paired sensor noise `{0, 0.02, 0.05}`, and an event window of `±1`. Each condition contains 64 physically executed blocked/free pairs. The current RGB frames remain exactly matched within each pair.

## Observed result

Across the 18 held-out conditions, current-frame equality remains exact. The risk head retains a positive risk/future Spearman association in every condition, with values from 0.568 to 0.963. AUROC ranges from 0.568 to 0.918. Seed 17 is consistently weaker than seeds 7 and 27, which shows that ranking stability is still unresolved. The paired position shift therefore supports transfer of the phenomenon across absolute locations, while it does not establish orientation or topology generalization.

The position-shift JSON, bootstrap intervals, and risk-coverage curves are stored in `v3_ood_summary.json`.

## Interpretation

The result makes a simple fixed-map explanation less sufficient. It still cannot distinguish a learned action-conditioned safety representation from a representation that exploits regularities shared by these layouts. The next required controls are orientation or topology shift, matched-coverage comparison for the learned and age-based policies, and ordinary-content and action-permutation controls.

## Decision

**Go for the next diagnostic stage.** The position-shift result is a supporting robustness result, not a complete safety-sufficiency validation.
