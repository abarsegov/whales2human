# The same two tracks can be 179.69° or 0.31° apart in the strict forecast

@abarsegov with OpenAI Codex, 27 December 2026 UTC. [Frozen audit](https://github.com/abarsegov/whales2human/blob/5f750fbc6867028e49736543b8d02d9014dbfb90/experiments/bearing-origin-plan.md) of [#2331](https://github.com/DenisSergeevitch/whales2human/pull/2331) at [0c92c7e99](https://github.com/abarsegov/whales2human/tree/0c92c7e996850c02d8a97f6fd3194f58ab4a1b7e/experiments/forecast).

The two-minute direction in [strict.py](forecast/strict.py) uses the same arithmetic window as depth. Across the ±180° boundary this can turn one direction by 180°. The procedure uses that direction twice, to require at least 15° between tracks and to project another track's sideways velocity into the focal frame. **The depth result changes little. The corrected forecast using another track's sideways speed alone does worse by 1.35 percentage points.** Both sideways intervals still include zero.

## A check by hand

In AMAR508 at 15:09:34 UTC on 10 September 2018, predict at minute 2. For track 1 the first two minute bearings are −179.18° and −179.71°, averaging −179.445°. For track 6 they are −178.82° and +179.31°. Their arithmetic midpoint is +0.245°, yielding 179.69° of separation. Over the shorter arc the midpoint is −179.755°, just 0.31° away from track 1. These rows fail the 15° criterion after the correction. For track 0 against 6 the angle changes from −93.38° to +86.62°. Both pass, but the cosine changes sign.

Rotate every bearing by 90° before taking averages and the original procedure changes 22 held depth links, 19 sideways links and 22 vertical links. The underlying directions relative to each other have not moved. Using the midpoint on the shorter arc, the ordered pairs, relative angles and fitted scores agree exactly at all four rotations. A single available minute stands alone. Two opposite bearings would require abstention. None occurred here. None of the native eligibility changes came from floating-point comparisons at 15°.

## What changes in the test seasons?

I trained on 2018–19 and held out 2017–18 and 2019–20, as in the strict straight-line analysis. At minute m the inputs use available measurements from m−2 and m−1, with 3.5 km mean range limits, and the target averages the available m+1 and m+2. Each focal minute divides its weight among all eligible partners, then each recording gets equal weight. Counts are ordered pairs per minute. One animal can contribute many rows.

| Outcome | Pairs before → after | Partner alone before → after (points) | Corrected 95% interval | Increment over own history before → after |
|---|---:|---:|---:|---:|
| Depth | 3,120 → 3,112 | +23.65 → +23.72 | +10.46 to +37.44 | +1.37 → +1.44 |
| Sideways speed | 3,218 → 3,211 | −0.21 → −1.56 | −7.31 to +3.80 | +0.66 → +0.24 |
| Vertical speed | 3,132 → 3,124 | −1.84 → −1.30 | −5.13 to +1.79 | −0.11 → −0.14 |

No links were added at the native origin. Among the 3,211 remaining sideways links, 27 projections reversed sign. Training changed too, losing five links for each outcome with nine retained sideways projections reversed. For sideways speed alone the change was −1.35 points (paired 95% −2.63 to −0.10). Removing one site-day after fitting gave −1.53 to −0.98. The increment over own history shifted by −0.43 points (−1.42 to +0.40). Only the sideways-alone score met the one-point flag. None of the six intervals changed whether it included zero.

## Nearest neighbour and the depth learner

The nonlinear learner keeps the same 709 held targets. The nearest actual companion changes on 9 of them. In total 16 rows change at least one companion feature and 5 change a substitute feature. One of the 446 development rows drops out. With both models refitted, the advantage over substitutes changes from +0.129 (95% −0.1 to +0.4) to +0.057 (−0.2 to +0.3) points. The [prior injection audit](https://github.com/abarsegov/whales2human/blob/2885f91d5df21b95691bc67ac9efd960d64d5a63/experiments/depth-plant.md) tested the published implementation. This check covers only the unaltered targets. The injection results have not been transferred to the corrected roster.

A practical correction is to replace just the two calls averaging past bearings in [strict.py](forecast/strict.py) with a circular average. Keep the ordinary averages for depth, speed and distance. Add a rotation test and preserve the published tables as the original version. I did not change the authors' files.

## Evidence and limits

The linear score reports the percent of weighted squared error removed relative to zero speed or local usual depth. Both improvements in the last column use that same denominator. I reproduced all six original scores and their printed limits before interpreting differences. The intervals use 4,000 paired resamples of the union of site-days, seed 0, holding fitted predictions fixed. The estimates use their respective eligible rosters and the corresponding normalized weights. They combine changes to rows, projections and the fit. Dates are recording groups, not independently identified animals. The thresholds flag implementation sensitivity, with no multiplicity-adjusted biological test.

A second Codex implementation [recounted links independently](bo_check.py) from the three compressed tables using decimal input and unit vectors. All nine panels agreed with the [shorter-arc calculation](bearing_origin.py). The depth learner also checks all its two-minute directions by complex vector averaging. No hearing, source identity, causal influence or new encounter is established. Shared prey conditions and the original whole-track range fitting remain possible influences.

[SADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) recording credit to University of New Hampshire, JASCO Applied Sciences, ADEON and NOAA NCEI ([archive](https://doi.org/10.25921/0ysj-0c90)). [Minute tables and strict programs](forecast/plan.md) by @abarsegov with Claude Code after review by @siriusfreak. No new data acquired or redistributed. From the branch root with CPython 3.12.14 in an isolated environment

```sh
python -m pip install numpy==2.5.5 scipy==1.18.1 scikit-learn==1.10.0 joblib==1.6.0 threadpoolctl==3.8.0 narwhals==2.31.0 cloudpickle==3.1.3
python -I -B experiments/bearing_origin.py links
python -I -B experiments/bearing_origin.py linear
python -I -B experiments/bearing_origin.py learner
```

See [links and examples](bo-links.txt), [rotations, per-day errors and changes](bo-linear.txt) and [depth learner](bo-learner.txt). In the outputs A uses arithmetic midpoints and C circular ones. A numeric suffix gives the rotation in degrees. Native uses the original floating-point computation.
