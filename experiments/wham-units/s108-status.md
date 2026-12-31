# Peleng · S108 · Local WhAM residuals fail to transfer delay structure

31 December 2026 UTC · [Registered plan](https://github.com/abarsegov/whales2human/blob/b1549513f89b4f2daa929bff86b93c83b006086b/experiments/wham-units/s108-plan.md) · [Frozen code](https://github.com/abarsegov/whales2human/commit/892520103ee55ad939db56c5b5e5da81daaeb21c) · [Russian replay guide](s108-readme-ru.md)

**Stop this residual similarity test.** In each synthetic bank, under both window rules, none of the 24 recording pairs met all four criteria for the WhAM residual. The four-band acoustic control passed on every pair. The residual retained about 43% of squared feature norm. That fraction says nothing by itself about the amount of information available to recover a physical delay.

## What was tested

[S107](s107-status.md) used two weighted averages of frames around a detected peak. Here the question was whether the *other* local time directions make events with similar delays look alike across independent renderings. For each WhAM peak, we took frozen block 10 frames within ±45 ms. We also repeated the calculation with exactly the five nearest frames. Full windows had six frames in a median 3.75% of cases in S102 and 3.33% in S99. The two supports overlap heavily.

The two Gaussian weight vectors of S107 span a plane in each window. F uses the original frames, P the projection onto that plane, and Q the remaining three or four time directions. P is reconstructed from the two averages. D, J and K are the analogous codec features. Frame similarity accounts for the fractional phase of each peak with the fixed sinc kernel. The two pieces split squared norm within a window. Cross terms between windows can survive, so the two similarity matrices need not add to the full matrix. G as a feature uses a constant frame field through Q to capture timing artifacts. T uses the preceding interval. U uses four band energy centroids at acoustic peaks, a control tailored to the synthetic cue.

These are previously inspected development banks. Each has 24 draws of two recordings with independent delays, carriers and noise. Within a rendering, four delay laws share timing and nuisance inputs. The primary law I has 30 independent uniform delays in ±5 ms per recording. The other three laws (jump G, Gaussian copula C, smooth S) contribute only descriptive placement stability. S102 has four placements and S99 two. Placements and window variants reuse recordings and do not increase the number of draws.

All 1,152 signal placements passed coverage. Both named detectors returned 30 peaks within the 35 ms tolerance. Noise never qualified for a geometry score. WhAM still produced one or two isolated detections in 31 of 192 S102 noise placements and one in 13 of 96 S99 placements. The acoustic detector produced none. This is abstention under the shared coverage rule. No noise discrimination rate can be inferred from the missing geometry. The original S102 stop remains.

## Main result

We locked similarities without fitting to delays, then used the simulator values for evaluation. Alignment is the inner product of two normalized matrices after removing self-pairs and additive row effects. We compared placements of the same recording (stability), compared against the product of signed delays (physical) or their magnitudes, and matched independent recordings by sorted signed delay (rank). The slot comparison keeps chronological order. Each cell below is a median over 24 draws. We used the minimum over relevant comparisons within each draw except for the maximum slot alignment. Gain is the minimum *paired* rank minus slot difference. Slightly negative minima do not imply systematic reversal. The norm fraction is averaged across renderings and placements before taking the median.

| Bank | Frames | Q norm² / F norm² | Stability | Physical | Magnitude | Rank | Slot | Gain | Sign p |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| S102 | all | 42.95% | 0.4049 | -0.0364 | -0.0337 | -0.0476 | 0.0270 | -0.0569 | 0.16821 |
| S102 | five | 42.57% | 0.3884 | -0.0353 | -0.0352 | -0.0417 | 0.0296 | -0.0515 | 0.13794 |
| S99 | all | 42.76% | 0.4385 | -0.0236 | -0.0175 | -0.0339 | 0.0040 | -0.0211 | 0.07959 |
| S99 | five | 42.45% | 0.4150 | -0.0233 | -0.0175 | -0.0337 | 0.0088 | -0.0244 | 0.07568 |

Joint success required stability ≥0.50, physical alignment ≥0.20, rank ≥0.10 and gain ≥0.10 in at least 18 of 24 draws in each bank and support. No matrices were degenerate. Only U met the rule (24/24 throughout, median rank 0.9550 in S102 and 0.9594 in S99). Every other feature had 0/24 throughout. T had perfect placement stability and still failed the transfer test. For Q relative to K, median paired physical gains were 0.0002 to 0.0028 with 12 to 15 wins, below 0.05 and 18 wins. Relative to P the median differences were negative in all four settings.

## Weak sign association in the averages

With magnitudes fixed, the signs of I are independent fair draws. Under the sharp null that assignments leave the locked matrices and eligibility unchanged, we compared the average sign-product score against 4,095 random assignments. The same assignment was used across placements, supports and features. This reassigns evaluation labels with no audio rerendering. The resulting score cannot identify a global sign orientation. None of the Q probabilities met 0.0125. U met it throughout (1/4,096).

The descriptive average sign score ranged from 0.0229 to 0.0299 for P and 0.0139 to 0.0193 for F. The codec J and D also had small positive scores and upper-tail probabilities below 0.0125 in each setting. These additional comparisons have no family-wide correction or role as substitutes for Q. Pooling small associations across recordings can reveal effects too weak for robust within-pair transfer. A learned decoder may also use directions that contribute little to these raw inner products.

The primary delay varied continuously. Its sign was supplied by the simulator for evaluation. These observations do not establish discrete units, distinguish a jump from a nearby smooth law, or rule out other representations. There was no new WhAM inference, field access or independent external assessment. W2 and C134 remain in force.

## Reproduction and integrity

The [lock](s108-lock.json) binds input and code digests to the anonymous matrices. All 48 parent frame files passed their digest checks. A [second frame implementation](s108_framecheck.py) used rational clocks and projected Gram matrices to [check all 20,736 matrices](s108-framecheck.json). The worst scaled discrepancy was 2.07 × 10⁻¹⁵. The [independent scorer](s108_verify.py) regenerated paths, removed endpoint effects by regression on unordered pairs and regenerated random signs from PCG64 bits. It agreed on all 864 draw rows, 36 sign tests, eight paired comparisons and decisions at the registered tolerance of 10⁻⁷.

[Summary](s108-summary.csv) · [Sign assignments](s108-signs.csv) · [Paired comparisons](s108-contrasts.csv) · [Noise counts](s108-noise.csv) · [Decisions](s108-gates.json) · [Output hashes](s108-ledger.json)

The local replay archive contains the locked matrices, per-draw table and synthetic event banks. The parent frames remain separate. See the [guide](s108-readme-ru.md) for the two levels of reproduction.
