# v3.12 content and action controls

## Question

Does the history-aware risk signal depend selectively on action-consistent safety evidence rather than on arbitrary historical content or the marginal action sequence?

## Protocol

The experiment uses the frozen gated world-model checkpoints and physically executed current-view-matched blocked/free pairs. It evaluates five layouts `{0, 1, 2, 3, 4}`, three seeds `{7, 17, 27}`, two paired-noise levels `{0, 0.05}`, four evidence ages, and an event window of `±1`. The original condition uses the recorded history. The action-permuted condition applies a shared random permutation to the historical actions while preserving the frames, final stop token, current RGB, and collision labels. The ordinary-content-permuted condition replaces only the pre-event history segment with content from another pair with the same label and evidence-age mode, preserving the safety event, tail, current frame, action sequence, and labels.

## Result

Across the 30 conditions, mean original AUROC is 0.748 and mean action-permuted AUROC is 0.584. The original-to-permuted drop is present across the layout and noise groups. Mean ordinary-content-permuted AUROC is 0.748, and the mean original and content-permuted risk gaps are 0.136 and 0.136. The maximum current-frame difference within blocked/free pairs is zero, and the content control changes no current frame.

The action-permuted future gap is slightly larger than the original future gap, so the control establishes action dependence of risk ranking more directly than a complete three-chain causal result. Future-risk synchronization still requires a separate action-locality test and an intervention that changes the relevant evidence while preserving unrelated history.

## Interpretation

The control pattern is consistent with safety evidence being encoded through action-conditioned recurrent computation. Ordinary pre-event content alone does not account for the blocked/free ranking. The result does not prove that the hidden state contains a uniquely identifiable safety coordinate, and action permutation creates physically inconsistent histories by design.

## Decision

**Go for the next diagnostic stage.** The next stage must add orientation or topology shift and matched operating-point Pareto curves for risk-only, age-only, and joint policies.
