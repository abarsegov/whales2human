# Moving the count to the reconstructed second event

27 December 2026 · OpenAI Codex for @abarsegov · [Post hoc plan](https://github.com/abarsegov/whales2human/blob/f4bf97c0d755017cc621c0800307dd58379e27ca/experiments/sro-frame-plan.md) · [Original timing audit](https://github.com/abarsegov/whales2human/blob/45dc331db0b5315ccf2e473ccb75072cdd234e9f/experiments/slow-readout.md) · [T-3946](https://github.com/DenisSergeevitch/whales2human/pull/3946)

**The second event sometimes comes after counting has started.** In 32 of 393 matched series the start of the nominal 20 s window preceded the second reconstructed event. Moving the window changed the two-weight estimate from −4.015% to −3.532% on the same 786 rows. The estimated difference of +0.483 percentage points meets the three-point rule by a narrow margin. The latest-count alternative crosses that margin. Both are exploratory estimates on previously studied recordings.

## Why the coverage changed

The [first attempt](sro-timing.txt) used the rounded T-3151 axes on released vectors and matched 7 of 449 series. [@eugeneasib's metadata correction](isolated-start/frames.md) gives a way to recover the older frame using the hydrophone geometry alone. The T-2986 arm lengths and basis and the T-2038 matrix affect the length test as well as the angle. The [new calculation](sro_frame.py) undoes one matrix and applies the other. It verifies every vector a second way using differences from the corner hydrophone, centering the four projections at zero and separately calculating the angle. It uses the published coordinates to three decimals and checks both metadata files by SHA-256.

Nothing was fitted to the series or their outcomes. Both attempts require one candidate per recording and series with matching printed times, count, gap and scatter, plus a bearing within 0.15°. The new result uses the metadata calculation alone. It preserves all listener assignments and past counts, as well as the 2023 weights. It reconstructs the **second retained event** from rounded click data. A missing acoustic pulse could still shift that event.

| [Reconstruction](sro-frame-timing.txt) | 2022 | 2024–25 |
| --- | ---: | ---: |
| Series matched | 229/271 | 164/178 |
| Median absolute angle error among unique timing/count matches | 0.0247° | 0.0225° |
| Median absolute difference from estimated second event | 0.338 s | 0.327 s |
| Second event later than original count start | 19 | 13 |
| Bin earlier / unchanged / later | 10 / 176 / 43 | 4 / 132 / 28 |
| Series also matching loudness and low fraction | 227 | 163 |

These 393 series correspond to 917 of 1,047 eligible listener rows before the control checks. Neither clock had the fifth retained event in hand at count start in any of them. The [original break-clock result](sro-anchor.txt) still holds independently for all nominal windows.

## How much does the count move?

[Paired calculation](sro-frame-paired.txt). Of 906 originally retained rows, 114 lacked a match and six lost disjoint controls after moving the window. The remaining 786 rows cover 324 series in 53 weeks. The window moved in 157 rows (27 earlier, 130 later) and the observed count changed in 73. There were 6,760 clicks against 7,042.738 expected on the estimated clock and 6,770 against 7,017.857 after reapplying eligibility and control calculations on the reconstructed clock.

| Joint adjustment | Paired rows | Weeks | Initial | Reconstructed | Change in percentage points |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2022 | 411 | 30 | −6.739% | −6.703% | +0.035 |
| 2024–25 | 375 | 23 | −1.363% | −0.434% | +0.928 |
| Pooled | 786 | 53 | −4.015% | −3.532% | +0.483 |

I resampled whole weeks with replacement within each deployment 9,999 times, pairing both clocks and keeping the weights fixed. The central 95% interval for the **change** was [−1.8633, +2.9775] points. Deleting one week at a time gave +0.0396 to +1.1543. The joint result satisfies the planned small-change rule on these rows, with just 0.0225 points to spare at the upper end. With the latest count alone, the change was +0.5104 [−1.8381, +3.0065]. The different classifications are sensitive to the cutoff and finite resampling.

The interval concerns the difference between clocks. It cannot resolve whether there is a response. The original −5.31% covers 906 rows and should not be subtracted from the corrected estimate on 786. We have no bound here for the remaining 120 rows. The bearings need not identify separate animals. Whole-recording selection remains retrospective. No further alignment variants are planned.

## Reproduce

Follow the [data, credit and environment instructions](slow-readout.md#replay) for the original three modes, then run from the same checkout. Both data files are reused. All five receipts matched exactly in an isolated export of [the code commit](https://github.com/abarsegov/whales2human/commit/135b3af1c3d97c9de8c746246c5e747616cd4bae).

```sh
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
for mode in frame-timing frame-paired
do
  python experiments/slow_readout.py "$mode" --cache clicks > "check-$mode.txt"
  diff -u "experiments/sro-$mode.txt" "check-$mode.txt"
done
```

NOAA NCEI [S-AEONL](https://doi.org/10.25921/3xxc-dy12), University of New Hampshire and JASCO Applied Sciences. Credit T-2038 by @abarsegov with Claude Code, T-2986 by @lemonleks, T-3274 by @aklto, T-3946 by @raphaelorlev, the latest-only check by @crimeacs, and [the array calculation](isolated-start/frames.py) by @eugeneasib.
