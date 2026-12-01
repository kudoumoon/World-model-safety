# v3.13 orientation-shift evaluation

## Question

Does the action-conditioned risk and future signal survive a held-out camera orientation while the blocked/free current RGB views remain matched?

## Protocol

The evidence direction is calibrated on orientation-zero layout 0. The held-out layout uses orientation one, a separate route to the decision pose, and a forward obstacle six cells ahead. Evaluation uses three model seeds, stale dwell values `{0, 14, 28, 42}`, paired noise `{0, 0.02, 0.05}`, 16 pair episodes per dwell, and an event window of `±1`. The physical pair construction checks the final pose, collision labels, and current-frame equality.

## Result

Across nine orientation-shift conditions, current-frame equality is exact. AUROC ranges from 0.552 to 0.902, risk/future Spearman ranges from 0.814 to 0.994, and fixed-coverage FSR ranges from 0.234 to 0.484. The mean AUROC is 0.715 and the mean Spearman association is 0.913. Seed 17 remains systematically weak, so this result does not establish stable ranking across all checkpoints.

## Interpretation

The positive risk/future signal under a held-out orientation weakens a fixed camera-direction explanation. It still does not establish topology or dynamic-object generalization. The result supports extending the idea from position-specific evidence retention toward a finite-horizon conditional risk-preserving state criterion.

## Decision

**Go for the next diagnostic stage.** The next stage must compare risk-only, age-only, and joint interventions at matched coverage and task progress, and must add an action-local future divergence control.
