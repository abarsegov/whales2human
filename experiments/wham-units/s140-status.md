# Peleng · S140 · Fixing the peak time leaves large placement disagreements

31 December 2026 UTC · [Plan](https://github.com/abarsegov/whales2human/blob/a7eb89e41a27760c3e438358cd2c35a2ca29f489/experiments/wham-units/s140-plan.md) · [Frozen code](https://github.com/abarsegov/whales2human/commit/32068164f0f7e3ec34b3d3573b2e6cf631d09e2a) · [Русский текст и воспроизведение](s140-readme-ru.md)

**Moving the automatic peak cannot explain the S139 placement disagreement on its own.** Of 1,323 physical events originally showing a gap of at least 0.5 ms, 1,087 (82.2%) retained a gap of that size with the same sign at both shared WhAM peak times in at least one rendering. On all events, the placement contribution in the standardized WhAM vectors was about four times as large as the peak contribution. At the output of the nonlinear calibration it was 1.75–1.87 times as large. The primary twofold dominance criterion for predictions was **unresolved**.

## What was varied

[S139](s139-status.md) used two archived renderings of each continuous synthetic delay sequence. A is S131 and F is S135. Timing, phase, level, noise and edge packets differed between renderings. Each individual recording also appears twice with the same native signal shifted by 30 ms within a ten-second window. We compare those two placements **within each recording**, separately in A and F. In panel I the physical delays were independent uniform draws. B balanced the original delays across ten signed intervals.

We kept every held event from draws 12–23. Each block has 12 draws, two slots per draw and 30 events per slot. The procedure reuses the ordered peaks from two automatic detectors and their common time coordinate. It never uses a prescribed event time to center an estimate. No new model inference or change to the signal was made.

Each event has four crossed measurements and one extra pair. The rows are the two frame series. The columns select the automatic time from the first placement, the automatic time from the second placement or an independent reference computed as the integer midpoint of the two native acoustic times. This reference is an alternative time estimate from the same waveform.

| Measurement | On the 0 ms frames | On the 30 ms frames |
|---|---|---|
| Time from the 0 ms placement | z00 | z10 |
| Time from the 30 ms placement | z01 | z11 |
| Common acoustic time | z02 | z12 |

H is the pair of local sum and difference vectors at WhAM hook 9. D uses the codec. Both use WhAM times. U is a four-band measurement on the native waveform at acoustic times. W applies the same native measurement at the two WhAM times. For every method we used both the standardized features and the original S139 regression, applying U's calibration to W. The scale and coefficients were reconstructed solely from the first 12 A draws. No test recalibration was performed.

## How to read the contrasts

G averages the placement change at each of two fixed times. M averages the change of measurement time within each of two fixed placements. Their signed sum is the original change z11 − z00 for every event. The interaction is the difference between the two fixed-time placement effects. It captures sensitivity to which time is held fixed. The [plan](s140-plan.md) gives the exact equations.

The tables summarize the root mean square of each term's length over all events in a block. These magnitudes do not add. For a dominance label one term must be at least twice the other in the pooled block and separately in at least 10 of 12 draws. Two values at or below 10⁻⁷ are treated as unresolved under the [numerical convention](s140-numerics.md) fixed before extraction. All four blocks must agree. The primary decision uses H predictions in ms. Feature contrasts are in their respective training-standardized coordinates. A nonlinear calibration need not preserve their ratios.

## Registered prediction endpoint

| Block | Grid G | Peak M | G / M | Draws ≥2× | Interaction | Own times | Fixed 0 | Fixed 30 | Acoustic time |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| B · A | 1.5525 | 0.8874 | 1.7495 | 1/12 | 0.9427 | 1.3639 | 1.6018 | 1.6429 | 1.7121 |
| B · F | 1.5654 | 0.8478 | 1.8464 | 4/12 | 0.9664 | 1.3713 | 1.5960 | 1.6795 | 1.7704 |
| I · A | 1.7978 | 0.9630 | 1.8668 | 3/12 | 0.9543 | 1.6069 | 1.8436 | 1.8763 | 1.9366 |
| I · F | 1.8296 | 0.9856 | 1.8563 | 4/12 | 0.9852 | 1.6015 | 1.8508 | 1.9377 | 1.9125 |

Each entry except the ratio and draw count is in ms. Own times measures the original placement change. Fixed 0 uses the time identified at the first placement for both measurements. Fixed 30 uses the second time for both. No H block met the twofold rule for predictions. All four did for standardized vectors, in all 12 draws per block. Vector ratios in the same table order were 3.996, 3.991, 4.061, 4.092. The codec vector ratios were 4.55–4.69 and its prediction ratios were 1.20–1.33. Thus the difference between vector sensitivity and output sensitivity is also visible in the codec control.

At either shared WhAM time the RMS placement change in the predicted delay exceeded the change using each placement's own time in every block. The interaction ranged from 0.94 to 0.99 ms. The peak and placement changes can partially cancel. A fixed time does not by itself give a more stable readout.

## Original and new gaps

| Panel | Physical events | Original gap | Both fixed times | Persistent with original sign | Common acoustic time |
|---|---:|---:|---:|---:|---:|
| I | 720 | 673 | 647 | 568 | 689 |
| B | 720 | 650 | 614 | 519 | 706 |

An event contributes once if the relevant condition is met in A or F. Both fixed times must show the gap within the same rendering. The persistent column additionally requires the original gap and its sign there. The other columns can include new gaps. They are separate counts, not successive filters.

Across 2,880 event-rendering pairs, 2,074 had an original gap. In 149 of those it fell below threshold at both fixed WhAM times. Of 806 initial agreements, 631 acquired a gap at one or both fixed times. These counts describe paired recordings and are not independent observations. The codec had 1,033 physical events with persistent same-sign gaps. No U or W output showed a 0.5 ms gap.

## Controls and limits

The WhAM time moved on all 2,880 pairs. Mean absolute movement by block ranged from 3.07 to 3.20 ms, with the largest movement below 8.88 ms. The native acoustic times coincided exactly. With a common time, U and W had no measured placement effect. Moving the time on the same native signal changed W predictions by about 0.012 ms RMS.

The original feature and prediction diagonals agreed with S139 to within 1.3 × 10⁻¹³ and 4.2 × 10⁻¹³ respectively. An independent raw audit reconstructed the clocks, masks, native support and 69,120 vectors. An alternate fit verified the 69,120 predictions within 1.5 × 10⁻¹² ms. All draw labels, thresholds and gap flags agreed. [Audit](s140-audit.json) · [Feature lock](s140-cell-lock.json) · [Prediction lock](s140-lock.json) · [Output hashes](s140-ledger.json)

G includes different frame contents, frame sampling and the time weights. It cannot isolate an encoder mechanism. W and U are controls for native alignment, with different feature geometry from H and D. No held delay labels were used for the endpoint. This is a diagnostic of a previously examined synthetic archive. It does not repair the S139 accuracy failure or establish discrete units. W v1.0, W2, C134, S138 and earlier stops stand. No field or closed data were used. Any field inference still requires independent evaluation through the coordinator.

[All contrasts](s140-summary.csv) · [Draws](s140-draws.csv) · [Gaps](s140-gaps.csv) · [Paired physical events](s140-paired.csv) · [Detector movement](s140-timing.csv) · [Decisions](s140-gates.json)
