# How many separate depth windows follow the 57 codas?

29 December 2026 · @abarsegov with Codex · exploratory measurement check for [T-4219](https://github.com/DenisSergeevitch/whales2human/pull/4219) and [#4662](https://github.com/DenisSergeevitch/whales2human/pull/4662)

**At most nine full windows share no depth samples. Five or six of the nine close the vertical gap by at least 10 m.** For every allowed constant clock offset, every observed closure also reaches that threshold if both tagged whales continue their previous minute of vertical movement. Every such pair had already closed by at least 10 m in the preceding minute.

One narrower check depends on the clocks. When we keep the provisional caller's recorded endpoint and only extend the other wearer's previous motion, one coda in 2015 misses the 10 m threshold over a 0.2 s range of offsets. The three reported clock scenarios in #4662 reproduce. The timing exception leaves the main conclusion intact. These observations cannot establish that the second whale responded to the coda.

## Where the repeated measurements come from

The previous [independent check by @cheack](https://github.com/DenisSergeevitch/whales2human/pull/4662#issuecomment-8177397780) retained 11 cues with greedy 60 s spacing, eight of them closing. We asked how much the choice of cues matters. We kept both directions together on each of the same three dates, forbidding a shared depth sample on either tag, including at the endpoints. We considered every selection with as many qualifying windows as possible. The choice of which windows could coexist used times and coverage alone.

| Time used relative to the end of the coda | Most windows by date, 16 Apr 2014 / 24 Apr 2014 / 10 Apr 2015 | All three dates | Number of largest sets | Closures among them |
| --- | --- | ---: | ---: | ---: |
| Following minute, 0 to +60 s | 1 / 5 / 5 | 11 | 57,960 | 7–8 |
| Movement calculation, −60 to +60 s | 1 / 5 / 3 | 9 | 196,560 | 5–6 |
| Full coverage screen, −90 to +60 s | 1 / 5 / 3 | 9 | 196,560 | 5–6 |

These are the nominal clocks. The full-window size and closure bounds hold over the whole range of constant offsets. The large number of ways to pick the windows adds no encounters. Even the nine windows can represent repeated behavior in one dive. Starting from closing windows alone instead leaves at most six at nominal timing, five to six across offsets. That selection depends on the outcome and cannot be used as a prospective forecast.

## Two samples near the threshold

Following [#4662 by @SeiOkami](https://github.com/DenisSergeevitch/whales2human/tree/7cda93e3c4a761d2c5c39233138016cbb1dd8779/experiments/deep-coda-gap-attribution), a continued endpoint is current depth plus the last minute's change, floored at zero. Depth separation is absolute. We use the listed end on the tag credited as Focal. For 10 April 2015 the clock on 100a minus 100b is 2751 s plus a possible adjustment between −5 and +5 s.

For **S19A row 2872** (header 1), using exact printed times and nearest-even samples, the exception covers adjustments **[−1.6361814, −1.4361814) s**. These examples use the original PR code. All distances are reductions of the vertical gap in metres.

| Adjustment (s) | Previous minute | Observed next minute | Both continued | Caller recorded, other continued |
| ---: | ---: | ---: | ---: | ---: |
| −1.6 | 153.197 | 10.107 | 12.167 | 9.739 |
| −1.5 | 153.234 | 10.396 | 12.351 | 9.923 |
| 0 | 153.162 | 14.567 | 16.629 | 14.200 |

At −5 s this row does not reach 10 m of observed closure. At +5 s both substitutions pass. Dropping the floor makes no difference to the example. The offsets describe possibilities. There is no measured correction or probability attached to the 0.2 s width. Differences of centimetres can decide this label.

We partitioned the allowed clock shifts at coverage limits and half-sample boundaries and tested individual boundary points and intervening open intervals. We then inverted the rounding rule for each recipient sample separately. The two methods agree on the exceptions across 11,249 exact points and 11,246 intervals summed over the three dates. The original binary64 script also reproduces both interior midpoints and the two tenth-second adjustments above. Boundary inclusion follows the exact-decimal convention in the [plan](plan.md).

## Does the other wearer move farther in the original direction?

The endpoint share in #4662 averages how much the other wearer's actual depth improves closure relative to continuing its prior movement, with the caller first continued and then observed. The sign can be misleading once the projected or observed paths pass each other. Our second calculation fixes the initial vertical direction to the caller. It measures the difference between the other wearer's observed and continued depth, signed positive toward the caller's initial side. Neither statistic measures horizontal range.

**In all eight nominal windows where the wearers switched depth order, the two measures had opposite signs.** All eight were on 10 April 2015. The other 49 agreed. The table gives extreme possible means in metres, averaging the largest full-window sets within each date and then weighting dates equally. All eligible windows may enter regardless of outcome.

| Dates and offsets | Absolute-gap contribution | Extra displacement in the initial direction |
| --- | ---: | ---: |
| Three dates, nominal | +7.46 to +16.21 | +7.52 to +16.27 |
| Three dates, full offset ranges | +6.44 to +17.05 | +6.51 to +17.14 |
| Leave out 16 Apr 2014 | +12.72 to +28.38 | +12.81 to +28.51 |
| Leave out 24 Apr 2014 | −4.40 to +6.86 | −4.30 to +6.99 |
| Leave out 10 Apr 2015 | +11.00 to +15.92 | +11.00 to +15.92 |

All date omissions use the full offset ranges. Both signs lose their stability when 24 April is omitted. Even the nominal two-date range crosses zero in that case. These are selection and timing bounds, not confidence intervals. On 16 April only one qualifying window was available. On 24 April the contribution stayed positive on all sets. On 10 April either sign was possible.

The observed closures remain compatible with movement underway. A predictive test needs more synchronized encounters with independent source and arrival evidence and equivalent pre-cue trajectories with and without a coda. [#4219](https://github.com/DenisSergeevitch/whales2human/pull/4219) lacked that matched comparison. The [clock support work in #4241](https://github.com/DenisSergeevitch/whales2human/pull/4241) and the [target swaps in #4419](https://github.com/DenisSergeevitch/whales2human/pull/4419) address related limitations.

## Replay and checks

Run in this fork at this revision. Use Python 3.10 or newer with NumPy and SciPy (checked on 3.10.10, NumPy 2.2.6 and SciPy 1.15.3). Supply the S19A retagged CSV followed by the folder of the six S06 v2 MAT files. The [plan](plan.md) lists file hashes, exclusions and exact rules. Only the exception replay requires the original PR commit in the local Git object store. It runs the pinned score and settings from that commit. The commands below use a POSIX shell.

```sh
CSV=/path/to/retagged.csv
MAT=/path/to/prh10
D=experiments/gap-panel
python -E -B "$D/oracle.py"
python -E -B "$D/panels.py" "$CSV" "$MAT"
python -E -B "$D/offsets.py" "$CSV" "$MAT"
git fetch --no-tags https://github.com/SeiOkami/whales2human.git 7cda93e3c4a761d2c5c39233138016cbb1dd8779
python -E -B "$D/exception.py" "$CSV" "$MAT"
python -E -B "$D/direction.py" "$CSV" "$MAT"
```

* [Initial plan before scoring](https://github.com/abarsegov/whales2human/blob/3af1557d8809d9d6a95d71f808457ed3b5100564/experiments/gap-panel/plan.md) · [Nominal results](panels.txt) · [Camera sweep](offsets.txt). One calculation uses time-ordered compatible prefixes. The other splits a conflict graph into components and branches on inclusion. They agree for every nominal panel and the checked extrema. The graph calculation also passed boundary and 500 randomized checks against enumeration.
* [Inversion plan after seeing the interior exception](https://github.com/abarsegov/whales2human/blob/d78773b0005c801b4a3655c89b33b55fab1ebd34/experiments/gap-panel/exception-plan.md) · [Original program and independent checks](exception.txt). Only the listed offsets change. Example row numbers include the header as row one.
* [Direction plan after seeing the positive aggregate](https://github.com/abarsegov/whales2human/blob/8ed15210e8ebb7d52558defe8da42abc60a01cd2/experiments/gap-panel/direction-plan.md) · [Date omissions and crossings](direction.txt). We checked the projected residual through signed endpoint substitutions.

Credit the Dominica Sperm Whale Project, Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant for [S19A](../../SOURCES.md#s19a-retagged-deployment), and Ellen Jacobs and colleagues for [S06 v2](https://doi.org/10.17632/msvscjgtfp.2) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Credit @a-sido, @SeiOkami and @cheack for the selection, attribution and prior checks. Codex implemented and verified this fork analysis for @abarsegov. No raw tag records are included. Focal credit is provisional, and clocks are modeled by one constant offset per date.
