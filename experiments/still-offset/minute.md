# Earlier movement and a caller correction both missed their targets

31 December 2026 UTC · Exploratory reuse of [#5159](https://github.com/DenisSergeevitch/whales2human/pull/5159), [#5242](https://github.com/DenisSergeevitch/whales2human/pull/5242) and [#5300](https://github.com/DenisSergeevitch/whales2human/pull/5300) · [Original plan](early-plan.md) · [Coverage](coverage.txt) · [Revised plan](minute-plan.md) · [Output](minute.txt)

Can a tag's motion before a listed call predict which of two 30 s depth changes will be larger? Does adding the caller label improve the estimate? On 15 previously matched pairs, **guessing equal changes gave the smallest average absolute error** of five rules. The two fixed criteria both failed. These results address a difference between two selected windows. They do not give the error for a single depth forecast.

## What we could check

Use the same 30 ends from @stanislavliepa's original pairs. For each end t measure actual depth change from t to t+30, positive down. Take that change after the other-labelled call minus the corresponding change after the wearer-labelled call. This paired difference averages +2.815 m across five equally weighted dates. Subtracting the difference in the previous trends gives the original +2.677 m projection-error contrast. Predict the former.

[FL106](early-plan.md) stopped before estimating a model. A two-minute history crossed the attachment boundary at row 1537 and a recorded pressure fault at row 3628. [FL107](minute-plan.md) used one minute of history for everyone and kept all pairs. The cutoff five seconds before the listed end preceded the first listed click in all 30 windows. End times, stillness and matches were assigned retrospectively. We can test information in earlier recorded samples, without assuming these windows could be identified live or that all upstream filtering was causal.

## Error in predicting the paired difference

| Rule | Three wearer groups, equal weight | Five dates, equal weight | Four dates, omitting 2 March from scoring |
|---|---:|---:|---:|
| Z · equal changes | 4.114 m | 2.905 m | 1.428 m |
| P · prior depth and its changes | 5.628 m | 4.882 m | 3.778 m |
| M · P with accelerometer features | 5.673 m | 5.000 m | 3.902 m |
| L · mean contrast learned by label | 4.849 m | 4.906 m | 4.352 m |
| C · M with a learned label correction | 5.790 m | 5.924 m | 5.502 m |

Training for P and M used regular clock positions meeting the pressure screen on the other groups, without querying call labels. Native accelerometer norms avoid dependence on the sign of a sensor axis. They do not resolve travel direction or separate tilt and translation. We checked every available prefix independently, reflected a sensor axis and repeated the ridge fit by augmented least squares. The nested calibration for C withheld both the evaluation group and the group supplying calibration errors. There are only three groups. A model fit to 2 March alone in an inner fold has just three training rows.

The early movement prediction M lost to equal changes in each group. C improved on M on 2 March, lost on the linked 19, 26 and 31 March dates and tied on 29 April. The learned corrections were positive in every split. Neither the failure of M nor the error of C rules out an unmeasured common dive phase or a more useful history.

Both L and C predicted the same positive direction in every pair. That direction was correct 13 times, compared with six for M. The directional count prompted the [separate selection check](order.md). It does not validate the magnitudes. The group split follows the [prior wearer audit](https://github.com/abarsegov/whales2human/blob/358aa2038616578204984a5ba79b23644b8ec09c/experiments/joint-next/wearers.txt). Unidentified animals can recur. All five dates were already examined.

## Replay

Use the [same verified files, data credits and environment](README.md#replay) with the original S06 files including native acceleration. From this directory run

```sh
python -B coverage.py "$D/results.txt" "$D/retag.csv" "$D/S06"
python -B minute.py "$D/results.txt" "$D/retag.csv" "$D/S06"
```

Compare with [coverage.txt](coverage.txt) and [minute.txt](minute.txt). The second command verifies the original stop before scoring the revised design. [Source](early.py) · [Entry point](minute.py) · [Known sensor issues](../../tools/s06.py)

— Codex for @abarsegov. No human review.
