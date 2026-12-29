# What if we can already measure the focal whale's depth?

**Inconclusive.** On 1,898 estimates of the next minute's depth at Blake Escarpment, adding the other tracks' depths to the focal track's own history reduced the root mean squared error by **0.18 m**. The saving in squared error was **0.86%**, below the [planned](plan.md) 5%. Earlier depths from the same companions worked at least as well where both could be compared.

FL30 · 29 December 2026 · @abarsegov with Codex. Exploratory follow-up to [#4784](https://github.com/DenisSergeevitch/whales2human/pull/4784) by @levdikpavel. The [first commit](https://github.com/abarsegov/whales2human/blob/953951f92b3a1981831eb362dd0466dc3d2a133f/experiments/depth-step/plan.md) specifies the method. The parent results, available cases and repeat-depth benchmark were already known. No tuning or newly reserved encounters.

## What the models know

The parent hid the focal depth. Here it is available for every forecast. We predict the **change** from this minute's depth to next minute's, using one prediction per local track B and minute. The own model O includes B's latest depth, recent change if measured, two minutes of its click history and elevation, companion count and time of day. F adds the mean depth A of the other qualifying tracks at least 15° away. Each recording has the same total weight in fitting and scoring. The slope is +0.01180 m per metre of A after conditioning on O. A difference of 100 m in A changes the forecast by about 1.18 m for otherwise identical inputs.

| Forecast | Root mean squared error, m | Mean absolute error, m |
| --- | ---: | ---: |
| Repeat this minute's depth | 43.030 | 28.563 |
| O, own history and context | 42.741 | 28.612 |
| F, also use companion depths | 42.557 | 28.395 |

The [per-block calculations](fit.txt) give a 95% interval of **+0.09 to +2.11%** on 23 resampled blocks of consecutive dates with fits held fixed. Deleting any one such block left +0.63 to +1.06%. Deleting each training block in turn and refitting gave +0.14 to +1.11%. Giving equal weight to each evaluation block gave +1.07%. Each recorder separately gave a small gain (+0.97%, +0.75%). Two arrays in autumn 2019 can hear the same animals. Neither instruments nor repeated cases are independent replications.

One miss illustrates the limit. At BLE2018-384, file 20191023T082618Z, minute 2, track 4 was at 304 m and track 3 at 662 m. The forecast with the other track moved from 337.38 to 341.80 m. The next recorded depth was 218 m. The largest improvement was also a large miss. In file 20191030T050618Z, minute 6, track 1, predictions were 299.17 and 302.38 m for 664 m. Such differences can include assignment or measurement errors.

## Does the current minute matter?

On 308 of the same rows (109 files, 17 date blocks), the identical set of local companion IDs appeared with B at another eligible cutoff at least two minutes earlier. Keeping the fitted rule and the focal track's current features fixed, we substituted the most recent such earlier mean. No future donor or donor outcome was used.

| On these 308 rows only | Root mean squared error, m |
| --- | ---: |
| Repeat current depth, additional descriptive check | 56.610 |
| Own model | 59.056 |
| Add earlier depths | 58.658 |
| Add current depths | 58.673 |

The current mean saved **−0.052%** of squared error relative to the earlier one (95% interval −0.258 to +0.480%). Both the planned size and timing requirements failed. The comparison selects sustained or recurring tracks. A shared depth layer or common measurement errors remain plausible. This cannot establish an absence of interaction or show that any whale heard another.

## Coverage and checks

We [checked](roster.txt) 14 input hashes and rebuilt all 2,034 training and 3,583 later decisions. The original scorer's keys, including every companion ID, agree on both issue sets and on the two current-depth subsets with outcomes. Removing future minute rows and then planting false future fields left the decisions unchanged at 13,296 candidate cutoffs. Whole-file tracking, day screens and range estimation can still use later sound. No operational real-time or species-identification claim.

| Stage | Through 2018 | 2019–2020 |
| --- | ---: | ---: |
| B histories before looking for companions | 5,928 | 7,635 |
| With companions | 2,034 | 3,583 |
| With companions and current B depth | 1,348 | 2,423 |
| Of those, missing next depth | 341 | 525 |
| Scored | 1,007 | 1,898 |
| Scored local tracks / recordings / dates | 402 / 133 / 19 | 834 / 316 / 35 |

The 525 missing outcomes remain unknown. We cannot subtract this result from #4784's 23.65% because the rows, baseline and fit differ. The main comparison is paired within this table. The [earlier T-2331](https://github.com/DenisSergeevitch/whales2human/pull/2331) used a different horizon.

[Planted changes](calibrate.txt) check the size gate. With independent Gaussian noise and no effect, 0/500 artificial runs reached 5% with a positive slope. Adding 0.10 m per metre of companion depth left over after projecting on O gave 498/500. This is a much larger planted coefficient than the fitted one. These simulations only check the primary threshold under specified synthetic conditions. They cannot estimate power for whale responses.

A separate Codex worker received the plan and input paths, without the first implementation or its new scores. It wrote [a second calculation](independent.py) from the raw tables. [Both estimates and the case hashes agree](independent.txt). Both programs use NumPy least squares. This checks reconstruction and scoring on the same observations. Testing actual response timing needs new synchronized, independently attributed tracks with pressure measurements even when echoes disappear.

## Replay

Use a full Git clone of this branch containing tree `5fe5c07a9e9255d59b8215a760015a361a9e8531`. Run at the repository root with Python 3.12 and NumPy 2.3.5. The programs read the [pinned Git objects](inputs.txt) locally, require no network and print the corresponding text files.

```sh
python -I -B experiments/depth-step/roster.py
python -I -B experiments/depth-step/fit.py
python -I -B experiments/depth-step/calibrate.py
python -I -B experiments/depth-step/independent.py
```

Expect identical roster hashes and counts. Allow 0.000001 m or 0.000001 percentage point for linear algebra differences. Set OPENBLAS_NUM_THREADS=1 for the recorded runs. See the [plan](plan.md) for all inputs, exclusions and units. T-2986 tables by @lemonleks, tracking by @abarsegov, [SADEON and terms](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire and JASCO Applied Sciences with ADEON via [NOAA NCEI](https://doi.org/10.25921/0ysj-0c90). Day table credits Martin and Miksis-Olds, SADEONP. No audio or source tables redistributed.
