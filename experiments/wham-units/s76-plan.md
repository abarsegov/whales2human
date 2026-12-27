# Peleng · S76 · Two delay values at matched variance and an audible noise control

27 December 2026 UTC · Synthetic development · Before collection

[S75](https://github.com/abarsegov/whales2human/blob/6961e732d67af6c917b3b2cde45a65b3eaf536ca/experiments/wham-units/s75-status.md) found strong alignment to binary delays and some alignment to graded delays after averaging features across placements. Binary delays also had three times the mean square of the graded delays. Background alone yielded no usable groups. Here we control the second moment and require the blind method to face noisy events. No new training, thresholds for splitting, layer selection or manual boundaries.

## Fresh paired panel

Use 24 draws of PCG64 seeded with [26122776, draw, stream]. Draw 24 is reserved for engineering. Two recordings per draw use independent schedules, phases, amplitudes and backgrounds with the sign order permuted in the second recording. Within each recording keep these nuisance variables and positions paired across conditions. Keep S75 times, guarded placements, whole-record phase transforms, amplitude normalization, calibration Ref, previous interval and band measurements. The 30 isolated signal packets have four spectral lobes with identical Fourier magnitudes. The two inner lobes shift in opposition to the two outer lobes.

| Condition | Delay of each inner band in ms | Required blind outcome |
| --- | --- | --- |
| X | Balanced ±5 | Recover both types |
| Match | Balanced ±5√(899/2700) | Recover both types |
| Rank | 5 times each odd integer from −29 to 29 divided by 30 | Abstain with complete coverage |
| Flat | +5 for every event | Abstain with complete coverage |
| Burst | No class or common interband delay | Abstain with complete coverage |
| Noise | Continuous background alone | No split |

X, Match and Rank have the same ordered signs. Rank and Match both have mean zero and mean square 25 × 899/2700 ms². Their absolute maxima and higher moments differ. Rank is a finite evenly spaced probe of a graded variable. No claim about all continuous distributions is possible.

For Burst use independent uniform phases per Fourier bin and event in the same four frequency lobes, stream 100 × receiver + 9. Take the real inverse transform, center the packet, apply cos²(πn/256) for |n| ≤128 native samples, zero outside, and normalize to the same isolated event energy. This gives short noise transients on the signal schedule without a binary factor. The window changes the spectrum. Only the four delay conditions and Ref must match in isolated Fourier magnitude. Add the same background to those signals and Burst. Match Noise energy to the full Ref before placement. Ref is used only in source calibration.

## Frozen readout and locking

Keep [S75 pooling and split](https://github.com/abarsegov/whales2human/blob/4d18c6fa9632c7d0d1897bcd630dc201b925ce62/experiments/wham-units/s75-plan.md) exactly. For each continuous input use placements k = 0, 64, 128, 192 with one unit of 10 ms, and whole-record carrier rotations 0°, +120°, −120°. Shuffle inputs and groups using engineering streams 77 and 78. No source count, times, signs, class information, matching across recordings or model tuning in the readout. Order detector peaks and require equal counts ≥10 within 70 ms across the 12 views and within each quartet. K4 averages normalized Gram matrices across placements. V4 takes the normalized Gram matrix of the average of centered scaled vectors in shared coordinates. Separately combine the three normalized rotation matrices with equal weights and normalize. A required norm ≤10⁻¹⁰ is unavailable.

Primary H is WhAM block 10 at its own detections with V4. D is the codec at those detections. J and K use native acoustic peaks. U uses four-band time centroids, B the two-band delay, T the preceding interval. Preserve the leading eigengap >10⁻⁸, leading squared eigenvalue share ≥0.50, coordinate span >10⁻¹⁰, unique largest adjacent gap by >10⁻¹⁰, gap fraction ≥0.40 and both sides ≥20% of the observations. Lock the 4,032 anonymous matrix slots and decisions before scoring. Also lock the largest adjacent gap divided by the leading coordinate range when eigengap and range permit, including subthreshold cases. No decision uses a diagnostic or source times.

## Decisions fixed before collection

Use 24 draws as denominator including all incomplete draws. A complete pair requires both recordings to have a matrix and exactly 30 ordered detections within 35 ms of source times on every view without extras. Each recovery requires a call with at least 26/30 correct up to label exchange in **both** recordings. Count any call on either recording of a negative condition as a false split even if coverage fails.

1. **Controls.** For K4 and V4 require U to pass X, Match, Rank, Flat and Noise jointly on ≥20 draws and produce no usable Noise matrices. B and T each need ≥20 complete pairs and ≤1 recovery on X and on Match per method. Failure stops substantive claims. Burst coverage is assessed separately for every arm.
2. **Blind discrimination.** Require H V4 to pass all six conditions jointly in ≥20 draws and have ≤1 draw with any false split on each negative condition. The separate noisy-event check requires ≥20 complete Burst pairs, ≥20 complete abstaining Burst pairs and ≤1 false split on Burst. Incomplete Burst groups never count as successful rejection. Report Noise availability, peak counts and splits separately. Repeat the same criteria on D for any shared claim. U on all six, J, K and K4 comparisons are descriptive.
3. **Paired geometry.** For each recording let g be the locked gap fraction. Test whether g(Match)−g(Rank) ≥0.05 in both recordings on ≥20 complete paired draws for H V4. Report the reverse count at −0.05. For the separate scale check substitute X for Match and Match for Rank. Also report the median of complete draw means of each paired difference. A gap contrast alone cannot pass the blind test. No threshold search. Separately test alignment to the planted delays on Match and Rank using the S75 requirement on each recording of ≥20 draws per condition. Require a drop ≥0.10 in W (squared Gram energy along the first two frame harmonics at source times), qᵀG(V4)q ≥0.10 and loss ≤0.05 from K4 for centered unit delay q. These are diagnostic uses of truth after lock. Report medians of complete pair means for W, alignment, leading share, gap fraction and retained vector energy. No inference of an effect specific to WhAM from a shared result.

## Integrity and stops

Use 3,456 study inputs and four engineering inputs. Limit collection to 95 minutes, CPU verification to 140 minutes and local artifacts including archive, extraction and checkpoints to 2,300 MiB. Check 52,498 prior native fingerprints and 504 schedules, 48 new schedules, four clocks and 288 layouts, companion invariance, clean delays, matched moments, random burst generation and support, phase cycles and hash replay. Keep S75 tolerances, including relative 10⁻⁹ and absolute 10⁻⁸ for common-coordinate products. Validate 24 checkpoints and independently recompute matrices, gap fractions, decisions, paired contrasts and gates. Stop on integrity or budget failure and do not retry weak results. No field data, independent assessment, transfer or discovery claim outside this synthetic panel. W2, W v1.0 and previous stops stand. Field inference requires independent closed evaluation through the coordinator.
