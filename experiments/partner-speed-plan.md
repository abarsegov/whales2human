# Does the timing of the other tag's speed matter?

VT · 26 December 2026 UTC · @abarsegov with OpenAI Codex · exploratory diagnostic frozen before new scores.

## Question

On the same five-click matches as [#3533](https://github.com/DenisSergeevitch/whales2human/pull/3533), the [previous reconstruction](whose-travel.md) found 38.54 mm lower mean absolute error for B's next five seconds of vertical travel using the movement term H alone relative to constant speed. About 103 mm of improvement came on the date with just three rows. Adding H times the change in click timing D improved the overall score by only 2.06 mm. [#3516](https://github.com/DenisSergeevitch/whales2human/pull/3516) tested a family of interaction predictors. Here we ask whether the **particular pre-series value** from A matters once the same kind of change in B's own speed has been allowed. A common movement state or a calibration effect might work equally well with older A, displaced A, or B alone. Keep the timing test separate and fixed.

## VT-01. Inputs and stop

Use the previous [reader](whose_travel.py) at b5400518e and the very same parent files and hashes, S19A and S06. Require exact recovery of the 68 previous cases, J and H, tagged clocks and pressure. Keep the connected records, sensors and duplicates within each date. Include no S01 copies. 078, 090 and 091 are all previously explored. The first two share a wearer and social unit. One date has been spent. No new allocation. Repeat-animal purging cannot retain the prescribed two training days in every fold. No new-animal or fresh confirmation claim.

For each B issue use the original five one-second pressure medians ending at floor(10 × (B end + 1 s)). Their endpoint difference divided by four gives signed v. Let J = 5|v|. Target Y is total absolute change in the next five one-second medians, measured from the last history median. For either tag the earlier signed speed ends at floor(10 × (its own start − 1 s)) using the same five-median rule. Call these speeds a and b. Rebuild A with that window shifted **earlier** by 5, 10, 20 and 60 s. Require every window to be complete, finite, equal to raw, outside the registered fault guard, and pre-issue. Apply one common mask to all conditions. Report losses. Stop if any date has fewer than two eligible rows. Nominal tag alignment and source limitations in [WT](whose-travel-plan.md) apply throughout.

## VT-02. Forecasts and decision

Write F(x) = sign(x) |v − x|, G = F(b), H = F(a). D is the previous absolute change in five-click irregularity at B, held fixed. Compare J and four fits to Y − J, through the origin, no intercept. Fit H alone to recover the old gain. Own uses [J,G]. Both adds H. Timing adds H×D to Both. Use least squares with equal total weight per training date, equal weight per row in date. Issue max(0, J + 0.8 × fitted correction). Train on two whole dates and predict the third, for each of three folds. Check against an independent direct solver. Report rank loss or numerical disagreement and stop on disagreement above 1e−8 m. Report mean absolute errors in mm, averaging dates equally.

Primary gain = Own error minus Both error. The fixed timing diagnostic = Both minus Timing. Require ≥5% of the respective reduced-model error, ≥10 mm overall and positive gains on every date. Report row weighting and all one-row omissions with at least two cases per date, refitting. Require positive mean after every omission and for a disjoint subset using the prior earliest-first rule for shared cases or overlapping pressure, including the added windows. A subset with under two rows on a date is unassessable. No pooled decision based on changing the weights.

## VT-03. Specificity

Repeat both gains for each stale A with B and all other inputs fixed. For specificity the aligned gain must exceed each stale gain by ≥5 mm. Then exhaustively rotate a within each B tag ordered by issue and key, using the Cartesian product of the six rotation counts including the identity. Keep v, b, J, D and Y at their original rows. Recompute H and refit every model. Count ties within 1e−10 m against alignment. For each diagnostic require at most 2.5% at least as large as observed. This is a two-diagnostic reference, without an exchangeability claim. Because the shifted speeds can come from later calls these are offline checks only. Also rotate D alone in the timing diagnostic for the same 2.5% requirement. No selection among controls.

## VT-04. Sensitivity before the extra gates

Conditional on these fixed dates use 500 paired sets of independent Gaussian errors (0.20 m row and 0.10 m date SD, NumPy seed 260126). Targets are floored at zero after adding noise to J and adding either nothing, a motion term or a timing term. Motion uses H residualized on Own and timing uses H×D residualized on Both. Standardize each by its equal-date RMS on the entire design solely for generating the artificial outcomes, at strengths 0.10 and 0.20 m. Score both **VT-02 size and sign** gates in every set with new fits. No rotation, deletion or stale gates in this diagnostic. Report it only as sensitivity to these specified injections. Do not infer field power or tune the real-data analysis.

## VT-05. Reporting limits

Archive and repeat, publish all outcomes on the fork. A surviving movement contrast still cannot say which whale led, heard, or responded. Constant-speed error can reflect a shared dive phase. Timing involves the selected series and a previous match, with any later calls left in place. Neither test establishes an effect caused by a click. No new PR or duplicate comment.
