# Peleng · S124 · The sign error model fails on the WhAM archive

31 December 2026 UTC · [Registered plan](https://github.com/abarsegov/whales2human/blob/c9a42141c57e32545f15ce73cb023e894930b5ad/experiments/wham-units/s124-plan.md) · [Frozen implementation](https://github.com/abarsegov/whales2human/commit/8bcf24d83c6fe0cc49ea3ebf64f68ad145f20d76) · [Russian guide](s124-readme-ru.md)

**Stop the proposed four-bin channel as a model of this WhAM readout.** Of the 42 wrong signs above 1 ms in [S123](s123-status.md), 39 occurred in the lower half of that interval. Both missed and wrong signs were much less frequent above 3 ms than the model predicted. The channel simulations below quantify the consequences of specific hypothetical corruptions. They cannot estimate the power of WhAM.

## Measured on the archived readout

We used the 48 synthetic I paths, with 30 independently signed events per path. One outcome required agreement of all three fits across both placements. The cut at 3 ms was the preregistered midpoint of the broadest calibration bin. Intervals are open on the left and closed on the right.

| Absolute delay | Events | Correct | Wrong | Unanswered | Coverage | Accuracy among answers |
|---|---:|---:|---:|---:|---:|---:|
| 1–3 ms | 563 | 320 | 39 | 204 | 63.8% | 89.1% |
| 3–5 ms | 587 | 452 | 3 | 132 | 77.5% | 99.3% |

We permuted the correct, wrong and missing outcomes within each of the four S123 magnitude bins while holding the magnitudes, true signs and path positions fixed. This conditions on the counts used for calibration. The null requires exchangeability within a bin. There were 8,191 permutations plus the observed outcome. The first two tests used upper tails and the others used doubled smaller tails. The threshold was 0.01/6 per test.

| Statistic | Observed | Permutation mean | Monte Carlo p |
|---|---:|---:|---:|
| Adjacent missing pairs | 170 | 166.58 | 0.3651 |
| Adjacent wrong pairs | 9 | 5.69 | 0.1044 |
| Missing at positive signs | 248 | 244.18 | 0.7126 |
| Wrong at positive signs | 52 | 44.94 | 0.1460 |
| Missing above 3 ms | 132 | 171.34 | 0.000244 |
| Wrong above 3 ms | 3 | 21.48 | 0.000244 |

Both last rows reached the smallest attainable two-sided p. These tests count outcomes among **all** events in each range. Conditional accuracy is descriptive. The failure concerns magnitude dependence within a broad bin. It does not demonstrate serial dependence. The other four checks are insufficient to establish independence. [Exposure counts](s124-outer.csv) · [Tests](s124-checks.csv)

## Hypothetical observations with known magnitudes

Each experiment had 48 independent sets of four synthetic paths matched exactly on all 30 magnitudes. G switches sign with probability 0.9. The smooth law S matches two adjacent moments of G. I has independent signs. S′ is a second realization of S. The statistic knows the competing laws and every absolute delay. Readout errors and erasures were generated independently conditional on magnitude bin. Rates came from known S123 I data, held fixed without calibration uncertainty. The flip probability in the smallest bin was capped at one half. The F intervention extrapolates error rates among answers to every event. U uses rates from the four-band acoustic measurement. [Rates](s124-rates.csv)

The test used the [S120](s120-plan.md) bounded paired weights with inclusive exact randomization tails. Each directional comparison required p ≤ 0.025. **All six rows separated G from I in 1,024 of 1,024 experiments.** The harder G versus S comparison therefore determined joint success. Intervals are simultaneous 99% Monte Carlo intervals over 24 rates. The required lower bound for joint success was 80%.

| Hypothetical input and score | Joint successes | Rate | Interval | False alarms on S versus S′ |
|---|---:|---:|---:|---:|
| E · exact | 970 | 94.7% | 91.8–96.9% | 28 |
| M · missing only | 793 | 77.4% | 72.6–81.9% | 31 |
| F · wrong only | 550 | 53.7% | 48.1–59.2% | 29 |
| B · both | 389 | 38.0% | 32.7–43.5% | 18 |
| A · same as B, adjacent pairs only | 57 | 5.6% | 3.4–8.5% | 17 |
| U · acoustic rates | 889 | 86.8% | 82.7–90.3% | 26 |

Only E and U met the power criterion. None of the smooth null counts exceeded its registered alarm limit. A completely uninformative sign channel gave zero contrasts. This tests a sign-blind observation model. The archived noise-only audio had no eligible series, so this stage supplies no estimate of false detections in background audio. [Power](s124-power.csv) · [Null control](s124-null.csv)

## What the interventions change

| Paired GS comparison | Gains | Losses | Net percentage points | Two-sided p |
|---|---:|---:|---:|---:|
| Remove sign errors, M versus B | 426 | 22 | +39.5 | 3.25 × 10⁻⁹⁸ |
| Remove erasures, F versus B | 189 | 28 | +15.7 | 1.56 × 10⁻³⁰ |
| M versus F | 292 | 49 | +23.7 | 2.99 × 10⁻⁴³ |
| Full filter versus adjacent only, B versus A | 359 | 27 | +32.4 | 3.42 × 10⁻⁷⁵ |

All four contrasts passed the paired discordance threshold of 0.0025. Under this channel, correcting wrong signs helped more than filling gaps at the prevailing error rate. A full filter also helped with identical observations. It propagates uncertainty through both erasures and unreliable visible signs. The B versus A contrast cannot isolate the contribution of gaps alone. [Paired tests](s124-contrast.csv)

## Verification and scope

One evaluation followed code freeze. A separate [verification](s124_verify.py) regenerated the original paths, outcomes, permutations and all simulated contrasts using joint hidden-state probabilities. It checked all 18,432 exact tail counts by integer polynomial convolution, all decisions and interval endpoints. The largest discrepancy was below 4 × 10⁻¹³. [Ledger](s124-ledger.json) · [Stops](s124-gates.json)

This is synthetic development with previously inspected recordings, matched training groups and synchronized masks. The simulation uses known magnitudes that a blind readout would have to infer. The archive check rules out the proposed transfer of its numerical predictions. No new inference on WhAM, no field or external tests, no conclusion about discrete units. W2, C134 and earlier stops stand.
