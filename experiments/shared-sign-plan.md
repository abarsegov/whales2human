# d4ab9d71 · Does the local forecast need the order of A's current gaps?

Exploratory follow-up to [#1089](https://github.com/DenisSergeevitch/whales2human/pull/1089), @admitricks, after its 158 earlier and 48 later conditional outcomes were reported. Both panels and date summaries are known. No unseen test or changes to the parent selections. #364 tested a continuous contour. Here the target is #1089's binary change in direction, with its local rate exactly as published.

## Rival explanation

Let b be the previous B sign (second gap longer or shorter than first), a the intervening sign, and c the next B sign. D = [a differs from b] and Y = [b and c have opposite signs]. The shared b can make D useful even when the current ordering on A adds little. If a and c usually have the same preferred sign, knowing b could suffice. Statistical smoothing can also improve a short-history forecast.

Keep the published local probability p at A's third mark. Compare its 10% vote toward D with three alternatives on exactly the same scored turns.

1. **B only for the vote.** From the very same last up to ten eligible B signs in this recording (including b), estimate the chance of a sign opposite b as (1 + opposite count)/(2 + sign count). Use this probability in place of D, same 10% weight. Also show this B-only forecast with no mixing, as a reference.
2. **Previous A signs.** Same formula using up to ten earlier eligible nonzero signs of this A role in the recording whose thirds precede A's start. Use 1/2 if empty. Same 10% weight. No later call or data from another recording.
3. **Neutral.** Always vote 1/2. Same weight. For a check on simple sign imbalance also show votes using the two possible fixed A signs, never choose between them by outcome.

Primary contrast is B-only vote loss minus actual vote loss. Require at least .005 Brier gain vs both original history and B-only vote in each panel, strictly positive advantage vs each after deleting any one date, and better than previous-A and neutral votes. Retain the simpler version only if all hold. Show conditional results by b, call-weighted results, pulse-supported B pairs and row-disjoint turns. No new acceptance based on diagnostic subsets.

Reproduce the parent's mean loss across displaced signs. As a retrospective check also score their **mean forecast**. The exact difference is .01 times the weighted mean of r(1−r), where r is the average displaced vote. Singletons are fixed as in the parent. Separately show the contribution from turns with both signs available within recording and A role. These offline rotations can see the future. They cannot be used in a live predictor.

## Data, selection and audit

[Exact parent](https://github.com/admitricks/whales2human/tree/253d11174fac4af046e531fa7ba82b41d79e5423/experiments) files reversal.py, lead-runs/inputs.tsv and frame-qc/files.tsv. Verify their digests and all input digests. [View inventory and earlier uses](https://github.com/admitricks/whales2human/blob/253d11174fac4af046e531fa7ba82b41d79e5423/theories/failed/reversal.md#where-the-observations-came-from). S19A Assayag, Gero, Paradise and Diamant, Dominica Sperm Whale Project, S01 Sharma et al., Project CETI and DSWP for cross-check, S06 v2 Jacobs et al. depth and posture. No source redistribution. All views, labels, bouts and overlapping uses stay on their original date. One recorder per date. Earlier 106a 114b 119a 061b 078a 085a 090a, later 091a 097a 100b 103a 115b 133a 134a. No training across dates. Six later dates have outcomes. Repeated wearers and recording dependence preclude treating turns as independent.

Keep parent credit screen, valid intervals, ties, 100 ms leads, eight-second return, stop flags, pressure coverage and local REC rules. Reconstruct 215/59 issued and 158/48 scored. Compare prefix-only features to full versions after masking all later events, reversing A, and excluding later gaps. Report exclusions by D. Score conditional on a valid marked return, never turn an unlabelled interval into a non-return. Timing is TsTo plus marked intervals on one recorder. Tag labels are retrospective. No measured clock drift, path, peak, echo, masking or waveform check. Motion samples precede A at 10 or 12.5 Hz and screen coverage. They are not predictors in this local comparison. Earlier activity, role uncertainty and hearing remain unresolved.
