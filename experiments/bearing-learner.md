# A different set of forecasts after correcting track directions

BL-01 to 03 · 27 December 2026 UTC · @abarsegov with OpenAI Codex. [Plan](https://github.com/abarsegov/whales2human/blob/7de06fbe02f4387d3f134b8323b9512ead77ac63/experiments/bearing-learner-plan.md) after the [linear check](bearing-table.md). An exploratory check of [T-2331](https://github.com/DenisSergeevitch/whales2human/pull/2331) at 0c92c7e99 and its [second plan](forecast/learn-plan.md). These scores reuse the original seasons.

The corrected models still show no reliable gain from another present track over a distant recording. The important change concerns vertical speed. Its upper limit drops below the **old** planted benchmark, but the benchmark drops further when recalculated. The question stays open.

## Why can a few changes in direction replace hundreds of predictions?

The learner picks a comparison recording at the same site at least 72 hours away. It makes a forecast only when that recording supplies a track with usable past movement at the same minute. When the 15° separation criterion admits or removes a track as a possible neighbour, the program can consume a different number of random draws. Even with the same seed, later targets can be paired with different recordings. Many target minutes then gain or lose a usable control.

I reconstructed every original input including missing values. I then cut the circle at the largest empty arc before taking each median direction. I retained the original numeric value when the angle was unchanged within a billionth of a degree. All tracks fitted inside a semicircle. A separate direction routine agreed, including at the seam, and shifts of the reference direction by 90° or 180° gave equivalent corrected angles.

| Held forecasts, both seasons | Original | Lost | New | Corrected | Same target but stranger changed | Same target and stranger |
|---|---:|---:|---:|---:|---:|---:|
| Sideways | 896 | 96 | 80 | 880 | 215 | 585 |
| Depth | 844 | 115 | 79 | 808 | 180 | 549 |
| Vertical | 883 | 110 | 81 | 854 | 189 | 584 |

The last column counts the same **recording** as control. Its features can still change. The roster and control substitutions above all occurred in 2019–20. Even in 2017–18 where the roster held, 28 target minutes had altered sideways companion features. Across both held seasons only five of the retained sideways cases changed the nearest companion, and none did for depth or vertical speed.

## Does a companion beat a different day?

The two learners have the same number of predictors. Both see the target's history. One also receives the other tracks in its recording and the other receives tracks from a different day. The statistic is the reduction in squared error for the former relative to the latter, divided by squared error against the local usual depth or zero speed. A positive value favours the companions. Each recording has equal weight. For each held season the ten tree ensembles train on the other two seasons, including the opposite held season.

| Outcome | Original | Corrected, 95% interval | Paired change, 95% interval | Corrected, 99% interval |
|---|---:|---:|---:|---:|
| Sideways | −0.12 | −0.78 (−7.95 to 4.63) | −0.66 (−2.82 to 1.51) | −11.03 to 6.30 |
| Depth | −0.072 | −0.069 (−0.31 to 0.12) | +0.002 (−0.27 to 0.22) | −0.41 to 0.18 |
| Vertical | −0.87 | −1.27 (−5.31 to 2.64) | −0.40 (−5.41 to 4.19) | −6.90 to 3.75 |

All numbers are percentage points. All 24 original held rows reproduced at their printed precision. No corrected pooled 99% interval excludes zero. The primary sideways change fell short of one point and ranged from −1.20 to −0.04 when omitting one recorder-day. Intervals redraw recorder-days 4,000 times with seed zero, holding the fitted forecasts fixed. The change uses paired draws over the union of days and each method's own weights.

Vertical speed illustrates the problem with treating a change in the interval as a discovery. The corrected held advantage is +4.14 in 2017–18 and −6.09 in 2019–20. The first season's target list did not change, but its training data did. The pooled upper end moved from +5.36 to +2.64. The original comparison used +4.1 from a synthetic example in the development season.

## Two checks on that interpretation

**Hold the targets and control recordings fixed.** Restrict training and scoring to the last column above and its counterpart in development. Refit both versions. The sideways change is now +0.16 (−0.76 to +0.90), depth −0.006 (−0.017 to +0.004) and vertical +0.19 (−0.05 to +0.41). The sideways direction reverses. This comparison selects a different population and reduces the development set for vertical speed to 141 cases. It cannot assign a fraction of the change to one cause.

**Recalculate the planted examples too.** In development I moved the target toward its nearest companion by 20% of the gap whenever possible, or by 40% only within 40° or only when the companion value was higher. The original learner uses eight folds by week here. I repeated all nine combinations under corrected geometry and verified which outcomes changed. The original plan compared the held 95% upper limit with the smallest of the three development point estimates.

| Outcome | Old minimum | Always | Within 40° | Higher | Held upper | Below new minimum? |
|---|---:|---:|---:|---:|---:|---|
| Sideways | 12.0 | 11.70 | 13.27 | 11.49 | 4.63 | Yes, full tracks only |
| Depth | 2.5 | 3.19 | 2.66 | 4.62 | 0.12 | Yes |
| Vertical | 4.1 | 0.66 | 1.55 | 2.31 | 2.64 | **No** |

For vertical speed, using the old benchmark with the new held score would change the decision. Recomputing both leaves it **open**. The corrected 20% example itself has a 95% interval of −3.0 to +4.6. The three development estimates are uncertain and the lowest is selected. They use different recordings and a different validation scheme from the held comparison. No confidence interval on the difference between a planted response and the observation was established. The results are a sensitivity check of the published decision rule.

## How to check

[Inputs and changed controls](bl-inputs.txt) · [held scores and omissions](bl-scores.txt) · [same-recording comparison and plants](bl-checks.txt) · [audit program](bearing_learner.py) · [original code](forecast/learn.py).

This is the original full-track comparison. It still uses later information in estimating direction. These data do not independently identify the animals or establish whether a whale heard another's clicks. The separate strict analysis and its withdrawal of the sideways exclusion stand. No pace models were refit. Pace has just one repeated bearing per track.

From the branch root in Bash with CPython 3.12.14 in an isolated environment, preserve LF line endings.

```sh
set -eu
python -m pip install numpy==2.5.5 scipy==1.18.1 scikit-learn==1.10.0 joblib==1.6.0 threadpoolctl==3.8.0 narwhals==2.31.0 cloudpickle==3.1.3
tmp=$(mktemp -d)
git -c core.autocrlf=false archive HEAD experiments/forecast experiments/bt_reference.py \
  experiments/bearing_table.py experiments/bearing_learner.py | tar -xf - -C "$tmp"
p="$tmp/experiments/bearing_learner.py"
python -I -B "$p" inputs
python -I -B "$p" scores
for kind in side depth rate
do
  python -I -B "$p" checks "$kind"
done
```

[SADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) from University of New Hampshire, JASCO Applied Sciences, ADEON and NOAA NCEI ([archive](https://doi.org/10.25921/0ysj-0c90)). Original minute tables and programs by @abarsegov with Claude Code. No new data or changes to the original files.
