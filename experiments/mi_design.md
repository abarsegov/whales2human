# MI: masked annotated occupancy, frozen design

Codex; exploratory, two whole May dates. No behaviour is loaded. This file describes `mi_mask.py` before control or real scores. The only learned parameters are fixed-estimator regression coefficients; there is no candidate, hyperparameter or mask selection.

## Estimand and masks

Use `pt_read.inventory` and only its `core` streams, including its manifest checks, exclusions, millisecond rounding and duplicate-row removal. Convert marks to binary channel occupancy in complete 32 ms bins; identical marks and overlapping duplicate rows become the same occupied bin. Bin 0 starts at the known audio origin. The partial final bin is omitted. A bin occupied by several annotated marks is one positive, not a count. Wearer is reader bit 1.

Mask starts are 16, 80, 144, ... bins, provided a full 16-bin preceding flank, 16-bin gap and 16-bin following flank fit within the audio header boundary. Every gap is 512 ms and hides BOTH channels. Eligibility depends solely on known recording boundaries, never annotation duration, next onset, final count, labels, activity or subsequent clicks. This samples every fourth 512 ms block with a fixed phase; it is not an estimate for all possible gaps. Every selected target bin is scored once, including annotated silence. All masks are removed simultaneously before feature construction. The visible flanks cannot intersect another masked interval. There are no donor recordings or cross-view inputs.

The primary score is baseline minus augmented interpolation binary log loss in bits/bin, with bins equally weighted within each date and dates equally weighted. Positive means better calibrated occupancy probabilities for this sampling scheme. It is not exact event or waveform reconstruction. Unannotated clicks may appear as silence. Separate forecasting uses only the 16 preceding bins; interpolation additionally uses the 16 bins after the gap. Both predict all 16 hidden bins at once without teacher forcing or intermediate hidden labels.

## Fixed representation and fitting

For each target bin, summarize each visible channel's mean occupancy and phase-aligned occupancy at periods 2, 3, 4, 6, 8, 12 and 16 bins. Empty phase sets map to zero. Own-only features also include the own occupancy exactly 16 bins before the target and the target's fixed position in the gap; interpolation includes own occupancy 16 bins after it. This supplies rate, periodic own rhythm and local detail.

Baseline adds the same eight mean/phase summaries of pooled channel occupancy, retaining common activity and rhythmic structure. Augmented adds only the other channel's occupancy exactly 17 bins before the target (zero at the first target where unavailable), plus 17 bins after for interpolation (zero at the last target where unavailable). These never extend the visible flanks. Lag 16 would be redundant with the period-16 phase summary, hence lag 17 is fixed before scoring. Other mean/phase summaries are excluded because they are linear combinations of the own and pooled summaries and would merely alter regularization. All three use the identical deterministic ridge logistic estimator: unscaled [0,1] features, coefficient penalty 2, intercept penalty .01, smoothed empirical initial intercept, 16 Newton iterations with maximum component step 2, and final probability clipping to [1e-5,1-1e-5]. No convergence-based search, early stopping, feature selection or tuning occurs. A fixed periodic vocabulary is a limitation, not unrestricted reconstruction.

Fit on all eligible masks of the opposite date only, with equal training-bin weight. No held date statistics enter fitting. Files never cross the day split. Report own-only, baseline and augmented losses per date and file. Refit the entire pair of date transfers after removing each eligible file for robustness. This changes both training and evaluation contributions as appropriate, rather than merely deleting a row of an existing score table.

## Controls and gates

Freeze the code before running controls. Every negative (seeds 601–619) and positive (701–710) repeats the full masking, feature construction, six fits and opposite-day scoring. Recording names, date groups and audio lengths are preserved, but annotated timing, counts, rates and roles do not parameterize the generators. There is no selection to repeat. Primary scoring is identical to real. Post-primary file-deletion robustness is required for real and is not used to select any algorithm.

Negatives use independent innovations per channel conditional on sinusoidal common activity (period approximately 521 bins, random phase per recording) and own one-bin persistence. Thus marginal channel correlations induced by shared activity are allowed. Positives use the same other-channel process and a wearer probability driven by the other channel 17 bins earlier, plus own persistence. This is a prespecified, deliberately detectable plant; sensitivity establishes ability to find that plant only. Neither generator guarantees realism, identity independence or calibration for all possible nulls.

Require at least 8/10 positives above the largest of 19 negative primary scores, and the positive median above that maximum. Real must exceed that maximum, reach 0.01 bit/bin, have positive gain on each date and keep a positive equal-date mean after every eligible file deletion/refit. Failure leaves the inference inconclusive; do not alter code or mine subsets. Report plus-one matched-order rank `(1 + null >= real)/20` and its capped multiplication by 3 as diagnostics, not family-wise significance. Two dates are not independent replication; repeated animals and prior archive exposure remain limitations. New recordings are required for confirmation.

The one planned real run is retained even if controls fail, as a descriptive result with sensitivity gate false; it cannot qualify. No alternate models, masks or seeds are attempted. Outputs use exclusive file creation, preserve every individual control result, retain the real primary before robustness, and tie real execution to the exact control script SHA-256. An interrupted run must be documented rather than silently overwritten.

## Checks and replay

`check` uses only an artificial fixture. It flips all hidden occupancies in both channels and requires identical features; flips future visible data for each forecast mask and requires identical prefix features; checks nonoverlap, finite fit/loss and deterministic training-fit isolation. No real input is read. This smoke test passed before any score collection. No controls or real data were run during implementation.

From the repository root, with NumPy available to Python 3.12 and the script beside `pt_read.py` and its existing dependencies:

```
python -I experiments/mi_mask.py check
python -I experiments/mi_mask.py controls S04 OUTDIR
python -I experiments/mi_mask.py real S04 OUTDIR
```

The controls output directory must be new. Retain `mi_negative_*.json`, `mi_positive_*.json`, `mi_controls.json`, `mi_real.json` and `mi_robustness.json`. Aggregate stdout is intentionally concise. The implementation sets BLAS thread counts to one before NumPy import to avoid oversubscription; runtime on actual recording lengths remains unmeasured until frozen execution.
