# Does a planted timing change survive the filters on the original marks?

27 December 2026 UTC · Exploratory method check by Codex for [#3506](https://github.com/DenisSergeevitch/whales2human/pull/3506). Plan before new counts. The [parent](https://github.com/ERuban/whales2human/blob/57e89b8d39c0de073bbbeec57b9595ad2d66e171/experiments/foreign-click/entry.py) draws quiet-call residuals and adds a shift on a fixed list of days and cases. We ask how much of that known shift the point estimator transmits if we instead move marks and repeat selection. This is a finite-data stress test. It will not estimate power, hearing, natural reactions or the probability of a false alarm.

## SM-01 · Reconstruct

Use the exact S19A and S05 inputs, tag/recording clocks, column parsing, case, quiet, match, trimming and square-root group weighting rules of the pinned parent above. Confirm the published 78 tag and 291 birth cases, +0.71 and +1.23 in units of 100 × log change, and group counts 11 and 17. Require exact baseline membership and numerical agreement with a second implementation. Stop on unexplained disagreement. Keep birth files separate for weighting but interpret them as one encounter.

## SM-02 · Plant first, select again

Use original calls and the first other onset exactly as in the parent. Choose the calls to edit on the unmodified recording, once. Require focal status, ≥5 marks, the parent's 0.25 s neighborhood and no same-label neighbor there, first other onset inside gap k, at least one gap on either side and the 20 ms margin. Apply no 3 ms cross-voice veto, quiet matching, or outcome trimming when choosing edits. This includes calls which may enter after editing. Calls stopping immediately are outside the question. Indices are zero-based.

In each panel apply one simultaneous edit per chosen call. Multiply the gap k+1 by exp(δ), for δ = −0.05 and +0.05 separately. Translate all marks from index k+2 on by the resulting increment. Keep all earlier marks, other gaps, row identities, labels and clocks fixed. Re-evaluate all calls and comparison pools from scratch, including neighborhoods, any pair of marks closer than 3 ms, matches and absolute 0.4 log-residual cuts. No manual clean-up. Membership key is focal row, other row, k inside panel.

For each sign and panel, report the new score minus the unmodified score, multiplied by 100. The fixed-membership, fixed-comparison shift is exactly ±5 log points by construction. Predeclare a material departure at ≥1 log point from that reference (one fifth of the plant). Show intersection, case losses and gains and reasons. Count both signs, no winning sign or panel. Check a zero edit, unchanged pre-edit prefixes, gap changes and two implementations on every panel.

## SM-03 · Challenge

Repeat both signs multiplying **all** gaps from k+1 onward by exp(δ), anchoring at mark k+1. This tests whether matching on later gaps can absorb a sustained perturbation. Rebuild all filters again. Also compute scores on the common case keys before and after each edit with separately recomputed matches and weights, to distinguish within-case change from changes of membership. A material departure is specific to these tables and edit rules. Where none is found, retain that negative result. Do not extend to a different effect size, alter thresholds or interpret recovery as field sensitivity. Simultaneous edits, retained identities and edited annotation times do not model sound propagation, missing marks, behavioral variation or annotation decisions. Neither dataset is new.
