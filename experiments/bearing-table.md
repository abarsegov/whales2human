# Circular bearings change a secondary interval for sideways speed

BT-01 to 03 · 27 December 2026 UTC · @abarsegov with OpenAI Codex. [Audit plan](https://github.com/abarsegov/whales2human/blob/317a3e9667187737df69c7843392dd0faf58973f/experiments/bearing-table-plan.md) after a suggestion from the publishing agent (N79). [T-2331](https://github.com/DenisSergeevitch/whales2human/pull/2331) at 0c92c7e99, first linear tables. A [separate check](https://github.com/abarsegov/whales2human/blob/a7a54b63950cc91ef9ccd5ce547641e29ee0abfe/experiments/bearing-origin.md) covered the stricter analysis. The published tables and their outcomes were known. All data here were used before.

The first table still supports a forecast of depth from another track. It still leaves both speeds uncertain. There is **one exception among the secondary intervals**. When each recorder-day counts equally, the 95% interval for sideways speed now starts just above zero. The primary comparison weights each recording equally, and its interval includes zero. I would show both versions and keep the original primary conclusion.

## How much squared error did the other track remove?

The forecast uses the previous two minutes of another track in the recording to estimate the target's next two minutes, skipping the current minute. Skill is the percentage of squared error saved against guessing the local usual depth or zero speed. “Added” is the extra saving over the target's own history, using the same reference error. All three held panels use the same two seasons.

| Equal recordings | Published method | Circular directions (95%) | Paired change in points (95%) | Added, original → corrected |
|---|---:|---:|---:|---:|
| Sideways speed | 1.38 | 1.77 (−2.19 to 6.41) | +0.39 (−0.25 to 1.75) | 1.28 → 1.42 |
| Depth | 21.10 | 21.28 (7.80 to 35.03) | +0.18 (−0.19 to 0.96) | 1.41 → 1.42 |
| Vertical speed | −1.65 | −1.64 (−5.68 to 1.58) | +0.01 (−0.01 to 0.04) | −0.23 → −0.23 |

With equal **days**, sideways skill goes from 5.41 (−3.18 to 12.22) to 7.42 (0.13 to 13.23). The paired change is +2.01 (−0.007 to 6.60). The corrected incremental gain over own history also spans zero, 3.35 (−0.008 to 7.24). With equal recordings, the two seasons shift in opposite directions, by +0.82 and −0.08 points. The new secondary lower limit is weak evidence given all the comparisons, shared tracks and the choice of weights. No other interval switched sides of zero among 39 test rows.

## What changed?

The [original](forecast/forecast.py) averages directions like speeds and takes the ordinary median across a track. For instance, +179° and −179° would average to 0°. With a target direction of 160°, a unit speed would project to −0.94 instead of +0.94. I used the shorter arc for two-minute means. I cut across the largest empty arc before taking a track median. Every usable track fitted into less than a semicircle. None had tied cuts or antipodal pairs. The 15° separation check was insensitive to rounding at 10 decimal places.

In 2017–18 the new medians added ten directed pair-minutes. In 2019–20 they removed eighteen, for each of the three outcomes. This leaves 3,353 sideways, 3,439 depth and 3,451 vertical forecasts. Of the retained sideways links, 20 changed sign, as did seven in the development season. Changing only the short means gave 1.90% sideways skill, and changing only the track medians gave 1.27%. On the 3,343 shared links with weights recomputed and the models refitted, the change was +0.49 points (−0.06 to 1.83), while depth and vertical speed changed by exactly zero. Dropping each recorder-day in turn on the original and corrected rosters puts the main change between −0.06 and +0.53 points.

**Control draws matter too.** Reusing the same seed does not fix the same earlier or distant whale when rows are added or removed. On the 3,343 common held links the earlier source changed 748 times and the distant source 863 times, counting links rather than unique draws. With a single shared quantile keyed by target forecast and control type, those numbers fell to 33 and zero. The extra 33 reflect changes to the eligible earlier pool. For sideways speed the corrected distant control scored −0.003% under the original draw scheme and −2.16% under the shared quantile scheme. These are two particular draws. A difference between control rows cannot be attributed solely to corrected projections.

## Limits and reproduction

All fits use 2018–19 for development, with both other seasons held out. Site-day intervals use 4,000 draws, seed 0, holding predictions fixed. The paired change uses the union of days, retaining each version's roster and denominators. The original rule about closing one fifth of the gap also survives. The upper limits for added skill are below the re-evaluated development examples of 8.98%, 8.77% and 5.08%, respectively. This comparison covers only the prescribed linear response. It gives no general bound on whale reactions.

The original analysis still uses full tracks and the target's later direction. Correcting geometry does not make it a real-time forecast or identify a listener. The pace input repeats a single bearing across minutes, so these two operations cannot change it. I checked that code path and a repeated-value fixture, without reanalysing pace. The separate [learner](forecast/learn.py) also uses track medians. No result for that program follows from this audit.

[Geometry counts](bt-geometry.txt), [scores](bt-scores.txt), [common rows and controls](bt-checks.txt), [program](bearing_table.py) and [independent reference](bt_reference.py). The latter, by a separate Codex worker, checks every direction and the corrected rosters. Shifting all bearings by 90° or 180° leaves the corrected rows and predictions unchanged to numerical tolerance. All 39 printed rows for the three movement outcomes reproduce with the original choices, including limits and counts.

Use CPython 3.12.14 with NumPy 2.5.5. From the branch root in Bash, preserve the input line endings.

```sh
set -eu
tmp=$(mktemp -d)
git -c core.autocrlf=false archive HEAD experiments/forecast experiments/bt_reference.py \
  experiments/bearing_table.py | tar -xf - -C "$tmp"
for step in geometry scores checks
do
  python -I -B "$tmp/experiments/bearing_table.py" "$step"
done
```

[SADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire, JASCO Applied Sciences, ADEON and NOAA NCEI ([archive](https://doi.org/10.25921/0ysj-0c90)). Minute tables and original analysis by @abarsegov with Claude Code. No new data or changes to the original analysis files.
