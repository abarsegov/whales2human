# Peleng · S141 · Do the recorded frame values and time weights reinforce or cancel?

31 December 2026 UTC · [S140 fixed-time contrasts](https://github.com/abarsegov/whales2human/blob/de8e576276d802de0d3c5a4483c8af0713395f30/experiments/wham-units/s140-status.md) · [Original readout](s139-plan.md)

## Scope and question

S140 found large disagreement between two placements of identical native signals even when both measurements used exactly the same automatic time. This study asks how much of that difference is associated with changing recorded frames at matched indices, changing the time weights alone, and their interaction. It tests whether the two signed contributions cancel. It cannot make the original readout accurate or establish discrete structure.

Use the inspected S131 and S135 synthetic archives only. Keep all 1,440 physical events from draws 12–23, two slots per draw, 30 events per slot, panels B and I. Compare placements within each recording separately for A and F. No pooling of the two renderings as independent events. No new waveforms, WhAM calls, layer or scale search, held delay labels for analysis, field or external outcomes. Keep S140 automatic times j = 0, 1 and acoustic midpoint A, with exactly the original paired event ordering. No anchoring by a true event time.

## Locked construction

For WhAM hook 9 (H) and the codec (D), take the two 459-row frame matrices X0, X1 used by S140. Pair by crop row number. Check clocks in units of 1/1,411,200 ms. At every row the time difference is 6,816,000 ticks and the stride is 24,576,000. These are mutual nearest rows. The shift is about 4.83 ms. It is not a common physical time for a pair of rows.

For each fixed j use the two original sets of normalized Gaussian time weights W0,W1, including the 45 ms inclusive support and zero weight outside. Centers are −12 and +12 ms with standard deviation 10 ms. Each W supplies the difference and sum of the two normalized lobes. Form zᵢₖ from Wₖ Xᵢ with the exact S139 standardization, and separately from its fixed nonlinear prediction in ms. Reconstruct the calibration once using A draws 0–11 as in S140. No adjustment on crossed examples. Cells z00 and z11 must reproduce S140.

For every event, separately at each j, compute

- Recorded values R = ((z10 − z00) + (z11 − z01)) / 2.
- Time weights T = ((z01 − z00) + (z11 − z10)) / 2.
- Interaction J = z11 − z01 − z10 + z00.
- Placement change P = z11 − z00 = R + T.

Report root mean squared Euclidean lengths, including each one-factor contrast in both settings of the other factor. Keep signed contributions in the calculation. Let K = 1 − RMS(P)² / (RMS(R)² + RMS(T)²), equal to −2 mean(R · T) divided by the same denominator. K is positive for net cancellation, negative for reinforcement. It measures a fraction of combined squared magnitude. Do not subtract RMS lengths or interpret K as a fraction of prediction error explained.

## Decisions fixed before measurement

Primary comparison is the H prediction for **each** WhAM time separately. For each time and each panel × rendering block of 720, label a contribution dominant if its RMS is at least twice the other's overall and in at least 10 of 12 draws. Require the same contribution across all eight blocks for a primary dominance finding. Independently label strong cancellation if K ≥ 0.5 overall and in at least 10 of 12 draws, or reinforcement for K ≤ −0.5 by the same rule. Require agreement across all eight for the primary cancellation label. Otherwise leave the corresponding question unresolved. If both RMS ≤ 10⁻⁷ set K to zero and neither direction qualifies. Apply the same summaries separately to the H vector, D, and acoustic midpoint as diagnostics. Count a prediction gap at |difference| ≥ 0.5 ms. For each fixed time and block report gaps on P, on each pair of single-factor paths, and persistence of a P gap with the same sign and threshold on both paths of each factor. These counts describe the whole sample. No post-selection on S140 failures or voting across endpoints.

## Physical-time and null controls

Also linearly resample X1 onto grid 0 and X0 onto grid 1 for active rows only. Use the two bracketing rows, never extrapolate. Apply the destination weights. For each common time, report the RMS residual compared with the original measurement on each destination grid and the RMS change from resampling the same frame series onto the other grid with its corresponding weights. Include counts of residual prediction gaps. This tests dependence on index matching. Linear interpolation smooths the signal and cannot recover missing frame contents. Neither these residuals nor R alone identify an encoder effect. T includes changed mask membership.

Before extraction, check constant and shared affine trajectories, copied frames, copied weights, factor-only changes, pure interaction, exact cancellation and reinforcement, tie thresholds, supports, interpolation on both grids and invalid boundary support. Require matching mask bits, native alignment, original input hashes, all 24 chunk hashes, S140 diagonal features and predictions, R + T = P and the squared norm identity. Independently rebuild measurements from raw rows using local normalized weights and interpolation. Independently refit by direct distances. Check all numeric outputs within 10⁻⁷, all decision and gap flags exactly. Freeze the implementation before crossing, store and seal the features and predictions before scoring.

One extraction, one raw check, one reconstruction, one score, one direct audit and one compact replay. Limit 180 CPU minutes and 7 GiB retained. Stop on a failed guard and record it before any repair. No parameter tuning or new data. W v1.0, W2, C134, S138 and earlier holds and duplicate limitations remain. Independent closed evaluation through the coordinator is still required before field claims.
