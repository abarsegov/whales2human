# Peleng · S125 · Weaker WhAM responses carry more sign errors, but the forecast fails its transfer test

31 December 2026 UTC · [Registered plan](https://github.com/abarsegov/whales2human/blob/1c39db1ea1f1a342263c16bdf4aa2f9a74dce9c0/experiments/wham-units/s125-plan.md) · [Frozen code](https://github.com/abarsegov/whales2human/commit/177bf44cdb9b4988d4fc3ff9720f5d5d2b309673) · [Russian guide](s125-readme-ru.md)

**The prespecified forecast did not pass.** On synthetic paths with independent signs, 47 of the 245 weakest agreed responses were wrong, compared with 3 of the 237 strongest. The gradient also appeared in paths with temporal structure. Its size did not translate to the required improvement in the probability forecast across whole draws.

## What was available at prediction time?

The outcome was an incorrect sign among events where all six S122 signs agreed. The H predictor used the smallest absolute calibrated response of the three H2 fits at two placements. It took no physical delay as input. Signed truth was used to learn polarity and bin error rates on independent-sign paths I in the training half. This is supervised calibration on previously inspected synthetic archives. Groups of recordings sharing background, all laws, placements and events stayed on the same side of the split. S102 provided the original projection fits and rank scales.

Using draws 0–11 to train and 12–23 to test, then reversing them, produced one forecast per answered event. The held halves are pooled **only for description** below. Quartile limits were set on the opposite half's I answers. GS pools the sharp G and smooth S laws. Each path contributes 30 events.

| H strength group | Errors / answers in I | Error rate | Errors / answers in GS | Error rate |
|---|---:|---:|---:|---:|
| Weakest | 47 / 245 | 19.2% | 104 / 508 | 20.5% |
| Second | 25 / 226 | 11.1% | 44 / 384 | 11.5% |
| Third | 15 / 235 | 6.4% | 23 / 460 | 5.0% |
| Strongest | 3 / 237 | 1.3% | 7 / 487 | 1.4% |

Coverage was 943/1,440 on I and 1,839/2,880 on GS. The remaining 497 and 1,041 events received no sign or probability forecast. This study cannot recover their signs. [Bin counts](s125-bins.csv)

## Whole-draw transfer

The Brier score is the mean squared difference between a predicted probability of error and the actual zero-or-one error. Lower is better. The constant K used the training error frequency with the same half-count smoothing as H. Passing required a relative reduction of at least 5% **and** at least 10 of the 12 held draws to improve (one-sided exact p ≤ 0.025). This had to hold against both K and the preceding interval T on both panels in each split. All four H calibration gaps had to be at most 0.05.

| Split | Panel | K Brier | H Brier | Reduction | Draw wins vs K | p | H calibration gap |
|---|---|---:|---:|---:|---:|---:|---:|
| 0 | I | 0.08535 | 0.08335 | 2.34% | 7/12 | 0.3872 | 0.0372 |
| 0 | GS | 0.08929 | 0.08490 | 4.91% | 8/12 | 0.1938 | 0.0288 |
| 1 | I | 0.08730 | 0.08335 | 4.52% | 10/12 | 0.0193 | 0.0410 |
| 1 | GS | 0.08564 | 0.08090 | 5.53% | 9/12 | 0.0730 | 0.0289 |

None passed both conditions against K. The gap requirement passed. H beat T under the joint criterion in split 1 only. Reported tails are individual conditional tests. Folds share data in opposite roles and do not supply independent replication. [All paired tests](s125-contrasts.csv) · [Metrics including G, S and C separately](s125-summary.csv)

## Controls and limits

The timing predictor T and the 15-event shift R did not beat K consistently. The disagreement rule D beat K in every held draw on I and GS. Across these panels, direct four-band acoustics disagreed with the WhAM consensus 264 times. **All 264 disagreements were WhAM sign errors.** Four additional errors occurred among 2,518 agreements. This strong positive control uses a second measurement that nearly determines the target in this generator. It gives no evidence that such a reference exists in the field.

The separate H1 magnitude proxy L had lower Brier loss than H in all four cells. The plan treated L as descriptive. No substitution or revised threshold was made. No evidence for a temporal switch or learnable units follows from ranking errors on known synthetic inputs. The original procedure used matched nuisance groups and synchronized automatic masks. Noise-only records remained ineligible. [Decisions](s125-gates.json)

## Verification

Before fitting, code review found transposed rendering and placement axes in the draft. The corrected layout passed an asymmetric grouping example before code freeze. One fitting lock sealed assignments, orientations and forecasts before scoring. [Ledger](s125-ledger.json) · [Independent audit](s125_verify.py)

The audit reconstructed clocks, ranks, the original sign counts, prediction bins and all metrics. Inverting every held sign and all non-I training signs left fitted parameters and predictions unchanged. All discrete decisions matched. Maximum numerical discrepancy was below 10⁻¹². No new WhAM inference, field data or external assessment. S124's observation-channel rejection, W2, C134 and all previous stops remain in force.
