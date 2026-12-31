# Peleng · S100 · Does the frame grid produce apparent alternation?

31 December 2026 UTC · Prospective synthetic mechanism test · [S99](https://github.com/abarsegov/whales2human/blob/1893f8ec8160f6cad85f80addce50f3c757eb9a2/experiments/wham-units/s99-status.md)

S99 stopped its unlabeled temporal readout. Even independent physical marks gave negative lag statistics L of .154 and .184 with frozen WhAM, against .021 and approximately zero on the true delays. No S99 discovery claim is reopened. Treat both old temporal directions as fixed measuring instruments. Test on new independent marks whether changing placement and interval phase can create or reverse apparent alternation. No claim about field behavior is possible.

## Why intervene

One encoder step P = 1536 × 16000 / 88200 = 40960 / 147 native samples. For the S99 integer interval D uniform from 2850 to 3250, −Re E exp(2πiD/P) is .204795. A pure phase measurement can therefore show negative lag with no dependence between marks. A local post-S99 calculation gives a ratio of expected lag sums near .232 for the centered 30-event cosine. The mean of observed ratios need not equal this benchmark. Test two different consequences of a frame response with no choice of frequency from the data.

## New recordings

Use 24 independent draws, two independent renderings in each, PCG64 [261231100, draw, 100 × rendering + stream]. Keep draw 24 for engineering, [261231100, 24, 91] for the anonymous storage permutation. Use S99 stream 7 for 30 independent signed delays uniform in [−5,5] ms, stream 3 for S99 times, gain, noise scale and phases, 5 for white noise, 6 for edge packets, 8 for the interval intervention. Equal-magnitude-spectrum four-band impulses and 16 kHz timing as in S99. Every signal panel of a rendering has identical event waveforms, marks and order. Edge packets remain fixed. Use the same two placements k = 0 and 3 (30 ms apart) in every panel, WC-01 converter, S89 frame, peak and placement checks and S95 logger. Placements are repeated measurements.

- **B** uses the old interval law with new realization. Taper the central 103520 samples starting at sample 28800, then leave 480 native samples of translation room within the standard 104000-sample slot.
- **M** and **W** move the complete tapered body of B by +139 or +279 native samples. This preserves intervals, noise and the full multiset of native samples. M is 0.499 of a frame, W is 1.001 frames. The special translations are interventions within the slot. Only the usual k-pairs are exact layout controls.
- **A** and **R** alter interval phase. Draw 15 independent integer bases from 3033 through 3097. Repeat the first 14 twice each. Add opposite offsets to the two copies of a base, ±139 on 12 pairs in A and ±278 on three pairs in R, zero elsewhere. Randomize directions, keep the singleton unchanged and apply one common random permutation of the 29 positions. Use B's start. A and R share the interval sum, sum of squares and duration exactly, since 12 × 139² = 3 × 278². Their higher moments and timing trajectories differ. A favors alternate phases and R favors returns. Include interval histograms, range, duration, realized negative cosine and clipping checks.
- **N** is energy-matched noise using the B background as in S99. Report peak counts and eligibility.

Hold local noise fixed in A and R by moving the original white-noise blocks [t−1152,t+1152) in event order before filtering and filling other samples from the original complement in order. A permutation independent of the white draws preserves their law. Verify that the pulse and its local noise agree in [t−1024,t+1024) after the 257-tap FIR, across all five signal panels at both placements. Verify exact translates, no clipping or overlaps, equal spectra, previous exclusions through S99 and no duplicate inputs, native or converted. Check every available schedule including prior engineering cases. S94 has no complete fingerprint manifest.

## Fixed measurement and lock

Verify S99 ledger 013cc34c95140f16c8f21ca0d7babe10476faa5e4602033145ba8ed441caec1d, lock, and saved directions. Use both frozen directions of each arm on every new recording with no fitting, labels or selection. Keep S99 normalization, anonymous placement matching, frozen peak detectors, ±45 ms contrast and arms H, D, J, K, U and T. H is primary (WhAM block 10 at WhAM peaks), D is codec at the same times, J and K substitute acoustic peaks, U is the native four-band centroid control, T the preceding interval. No pairing between panels in extraction. Pair the two placements only with equal counts ≥10 and ≤70 ms spread over both clocks. Lock event vectors and scores before looking at timing treatments or truth. After lock, require chronological coverage of 30 peaks within 35 ms of true times for every signal input. Never drop a failed draw.

## Paired diagnostics

Each rendering and old direction supplies one score vector per panel. Use centered Pearson correlations. Write m and w for correlations of B with M and W respectively. L is the S99 negative lag statistic, −2 Σ x_i x_{i+1} / Σ(x_i²+x_{i+1}²), computed on centered scores. Report it for all signal panels, plus the same calculation on the centered physical marks. Compare A and R on identical marks.

After lock only, fit centered cosine and sine at the specified P by least squares to B's centered scores using the actual synthetic event times. Apply those same coefficients to the two centered columns evaluated at M, W, A and R. Report correlations between predicted and measured scores with no refit or sign reversal. This test uses physical times as an instrument diagnostic. It cannot be used for discovery. No alternative harmonic or period. Charge undefined comparisons as failures.

Take the mean over both directions and renderings within a draw for each metric. Use 24 draws, not the 96 dependent comparisons. Report per-draw means, medians across draws, counts, and the number of draws passing each requirement separately in all four comparisons. A primary joint signature in a draw requires

1. w ≥ .80, m ≤ 0 and w−m ≥ .50.
2. L(A) ≥ .15, L(R) ≤ −.15 and L(A)−L(R) ≥ .50.
3. Predicted versus measured correlations on M, W, A and R each ≥ .50.

Require ≥20/24 joint H successes, ≤1/24 T successes and ≥20/24 U controls with w and m ≥ .90 and |L(A)−L(R)| ≤ .10. Require ≤1 noise-eligible draw (either rendering), and mean B L ≥ .10 across draws in H to claim replication of the original nuisance response. Compare H with D descriptively. A shared codec signature would limit attribution to WhAM itself. Report paired one-sided sign tests, excluding ties, for w−m and L(A)−L(R) by arm. Their two p values cannot replace the joint criteria. No positive result for a part rescues a failed joint claim. A null result cannot exclude higher harmonics or other nuisance factors. Even success would show a sufficient measurement mechanism in this design, not that it explains all of S99.

## Limits and stopping

Publish design and freeze core before new study generation. Run analytic and engineering fixtures. One CPU preflight ≤1,500 seconds, one GPU pass ≤3,600 seconds for 576 inputs, one blind lock, one scoring pass and independent audits. No retries of measurements, no changing thresholds or selecting subpanels. Stop on integrity, coverage or resource failure. Preserve verified partial engineering status on a stop. Verify synthesis, schedules, conversion, clocks, peaks, features, projections, aggregate tests and gates independently and include a portable replay. Require exact decisions and normalized score errors below 10⁻⁷. Allow 180 CPU minutes total and 5 GiB of additional storage. Use only prior local weights and synthetic inputs. No field data, external assessment, schedule changes or other publications. W v1.0, W2, C134 and the S99 stop stand.
