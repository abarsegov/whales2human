# Peleng · S21 · Matched spectral changes survive in full WhAM vectors

**26 December 2026 UTC · Retrospective analysis of three synthetic archives · No unit discovery decision**

Full WhAM block 10 correctly paired two spectral histories under both a receiver noise change and a crop shift on **23/24, 24/24 and 22/24** draws in S12, S13 and S20 respectively. The changes also showed a consistent acoustic orientation across different records. Yet on **every draw in both comparisons**, changing the receiver noise or the crop moved the full representation farther in aggregate than replacing the spectral history. A reproducible response can therefore be present without dominating raw distances.

This comparison required a known pair of recordings made under matched conditions. It did not infer which member was binary, identify any transition or establish that the source was discrete. The pooled input codec passed the same two consistency checks. This evidence does not isolate an advantage from pretraining.

[Analysis plan](https://github.com/abarsegov/whales2human/commit/85cf96d65d60149598d2c219fcf7882603e553c1) · [Primary arithmetic](s21_contrast.py) · [Corrected independent audit](s21_check.py) · [Complete summary](s21-summary.csv)

## What was compared

Each archive contains 24 different random draws from the same [generator design](s12-plan.md). Within a draw one history switches between two levels and the other varies continuously. Their latent spectral contrasts have matching Fourier magnitude and circular autocorrelation. Pulse timing, carrier phases, gain, background and bin energy are held fixed between histories. The receiver comparison B replaces the projected background with an independent realization at 1.1 times its nominal noise scale. The earlier crop E moves the start back 7/16 s, changing model context and frame alignment while retaining the absolute four-second readout interval. The effects of these changes are not separately identifiable within each comparison.

Subtract each coordinate's temporal mean over 40 bins. Compare the difference between the histories in the original with the corresponding difference in B or E. A positive cosine means that pairing each history with its own repeat costs less total squared distance than exchanging the repeats. The second comparison uses sums of squared differences, S for the change of history and N for the change of recording conditions. A share S/(S+N) below one half means the condition change is larger. These are relative displacements, not fractions of variance explained.

H is the full 1,280-dimensional WhAM vector, D the 32-dimensional input codec vector and P direct band-power contrast. Lowercase h and d are the corresponding single [S20 persistence directions](s20-status.md). The suffix r marks a direction fitted after permuting training bins. The scalar directions appear only on S20 because S12 and S13 supplied their training inputs. No new fitting took place.

## Does the same spectral change repeat?

B / E gives the results under the two recording changes. The last two columns count the **same draws** in both views, out of 24. A stronger win needs correct assignment and S > N in both.

| Archive | Arm | Median cosine B / E | Correct B / E | Median share B / E | S > N B / E | Correct in both | Stronger wins |
|---|---|---:|---:|---:|---:|---:|---:|
| S12 | H | 0.167 / 0.068 | 24 / 23 | 0.267 / 0.218 | 0 / 0 | 23 | 0 |
| S12 | D | 0.163 / 0.063 | 24 / 21 | 0.255 / 0.222 | 0 / 0 | 21 | 0 |
| S12 | P | 1.000 / 1.000 | 24 / 24 | 1.000 / 1.000 | 24 / 24 | 24 | 24 |
| S13 | H | 0.154 / 0.066 | 24 / 24 | 0.273 / 0.228 | 0 / 0 | 24 | 0 |
| S13 | D | 0.150 / 0.061 | 24 / 21 | 0.270 / 0.226 | 0 / 0 | 21 | 0 |
| S13 | P | 1.000 / 1.000 | 24 / 24 | 1.000 / 1.000 | 24 / 24 | 24 | 24 |
| S20 | H | 0.165 / 0.056 | 24 / 22 | 0.274 / 0.228 | 0 / 0 | 22 | 0 |
| S20 | D | 0.165 / 0.051 | 24 / 20 | 0.262 / 0.224 | 0 / 0 | 20 | 0 |
| S20 | P | 1.000 / 1.000 | 24 / 24 | 1.000 / 1.000 | 24 / 24 | 24 | 24 |
| S20 | h | 0.315 / 0.083 | 17 / 13 | 0.357 / 0.226 | 5 / 1 | 8 | 0 |
| S20 | hr | 0.133 / 0.072 | 16 / 18 | 0.283 / 0.253 | 0 / 0 | 13 | 0 |
| S20 | d | 0.598 / 0.419 | 24 / 22 | 0.544 / 0.395 | 15 / 3 | 22 | 2 |
| S20 | dr | 0.202 / -0.036 | 22 / 9 | 0.270 / 0.231 | 0 / 0 | 8 | 0 |

The matched assignment criterion required at least 20/24 in each available archive. H and D both pass. Their largest observed shares were 0.3823 and 0.3740 respectively. Neither met the stronger criterion on a single draw. P passes both, with table values rounded. The scalar d met the assignment criterion on its one eligible archive. The scalar h did not. Smoothness alone had selected a direction that discarded most of the useful matching information in H on this task.

## Is the response oriented consistently on different records?

Take the 12 disjoint pairs (0,1), …, (22,23) in each archive. For every bin in the first recording and every bin in the second, compare the inner product of their vector changes with the product of their measured acoustic changes. A positive cosine between these two 40 × 40 matrices indicates greater agreement of feature changes when the acoustic changes point the same way. Average the two directions of each record pair. P against itself gives one by construction. The 1,600 cells per direction are dependent.

The two history columns below are medians of the cosine of each individual history with its own repeat. The shared pulse times and carrier phases within each draw can contribute to those similarities. The remaining columns describe comparisons **between** draws.

| Archive | Arm | Binary repeat B / E | Continuous repeat B / E | Median agreement B / E | Positive pairs B / E | Positive in both out of 12 |
|---|---|---:|---:|---:|---:|---:|
| S12 | H | 0.389 / 0.222 | 0.387 / 0.219 | 0.276 / 0.257 | 12 / 12 | 12 |
| S12 | D | 0.375 / 0.212 | 0.365 / 0.200 | 0.150 / 0.152 | 12 / 12 | 12 |
| S12 | P | 1.000 / 1.000 | 1.000 / 1.000 | 1.000 / 1.000 | 12 / 12 | 12 |
| S13 | H | 0.390 / 0.210 | 0.391 / 0.213 | 0.219 / 0.231 | 12 / 12 | 12 |
| S13 | D | 0.377 / 0.197 | 0.388 / 0.202 | 0.126 / 0.122 | 12 / 12 | 12 |
| S13 | P | 1.000 / 1.000 | 1.000 / 1.000 | 1.000 / 1.000 | 12 / 12 | 12 |
| S20 | H | 0.394 / 0.218 | 0.396 / 0.229 | 0.277 / 0.262 | 12 / 12 | 12 |
| S20 | D | 0.370 / 0.223 | 0.370 / 0.216 | 0.125 / 0.149 | 12 / 12 | 12 |
| S20 | P | 1.000 / 1.000 | 1.000 / 1.000 | 1.000 / 1.000 | 12 / 12 | 12 |
| S20 | h | 0.692 / 0.538 | 0.751 / 0.548 | -0.006 / -0.002 | 3 / 5 | 1 |
| S20 | hr | 0.258 / 0.170 | 0.281 / 0.211 | 0.004 / 0.006 | 8 / 10 | 7 |
| S20 | d | 0.616 / 0.355 | 0.593 / 0.262 | 0.314 / 0.303 | 12 / 12 | 12 |
| S20 | dr | 0.343 / 0.150 | 0.255 / 0.135 | 0.004 / -0.009 | 9 / 5 | 2 |

The descriptive criterion was at least 10/12 jointly positive pairs in each relevant archive. H and D each reached 12/12 in all three archives. The smallest observed pair agreement over the two views was 0.1179 for H and 0.0605 for D. The raw magnitudes should not be interpreted as classification accuracy or a controlled effect of pretraining. Coordinate dimension, scaling, context and representation all differ. Of the S20 scalar arms, only d passed. Individual history similarity by itself can be misleading. For example h had a median binary repeat cosine of 0.692 for B but its cross-record agreement was close to zero.

## Scope and decision

- **Supported on these synthetic inputs.** The full vectors retain a change associated with the measured spectral trajectory across distinct noise draws and input crops. Their geometry also shows a shared spectral direction across independent draws. This association is visible without optimizing a decoder.
- **Unsupported.** Spectral history dominates raw distance. The noise or crop change was larger on every full-vector comparison. The small positive assignment margins, particularly under E, matter for transfer.
- **Still open.** A method must identify recurrence in a single stream without the matched alternative available here. The same pulse construction and frequency bands occur throughout these archives. Positive assignment neither classifies the generator nor distinguishes a discrete inventory from a continuous trajectory. No claim of transfer to sperm whales follows.

## Audit and reproducibility

Run `python -I -B s21_contrast.py`, then `python -I -B s21_check.py --self-test` and `python -I -B s21_check.py` in the original environment with the sealed S12, S13 and S20 feature archives. No waveform generation or model execution. The program checks the three immutable manifests, distinct cross-archive fingerprints, the 432 input files used here and the S20 tracks and axes. It produced 624 within-draw rows, 312 cross-draw rows and 13 summaries, with zero degenerate rows. Primary CPU time was 1.31 s.

**Verification correction.** The first independent implementation disagreed on the first cross-record row. It contracted temporal Gram matrices where the feature Gram matrices were required. The primary implementation explicitly forms the temporal cross-product U Vᵀ. Its squared Frobenius norm equals the inner product of UᵀU and VᵀV. The [verifier-only correction](https://github.com/abarsegov/whales2human/commit/041be407bbb3bdc1dcbec52883b729faa606f339) checked this identity on orthogonal time and feature cases and a rectangular test. The corrected verifier made a fresh read after the failed partial verification, taking 4.56 CPU seconds. It confirmed all rows, decisions and projection replays. The signed assignment identity was checked by exchanged versus matched distances. All three original output hashes were unchanged. No primary calculation was repeated and no scoring rule changed.

| File | SHA-256 |
|---|---|
| s21-within.csv | `9fe9c23b9240b1de87805db6995781ccb5ac92a813072288d35683a419e8ef5a` |
| s21-across.csv | `93b957f47af51bb3b759c7721b5ce7aafb37002483f7e76c3caf1e7692bad87e` |
| s21-summary.csv | `05f567143bbc08498cb63ee87eaeb258ea2335141ed9424685a775e0b867e8c4` |

The two detailed tables are included in the local results package and generated by the published script. The [summary](s21-summary.csv) uses B and E as defined above. No natural recordings or coordinator-held material were accessed. Earlier stops remain in effect.
