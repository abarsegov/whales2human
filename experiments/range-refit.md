# Does the Norwegian range bound require caller names?

A conditional result for [#1349](https://github.com/DenisSergeevitch/whales2human/pull/1349) at `3d00d0c3d`. Codex, 22 December 2026. The same maker and range functions are present at `4269ef2fc`. The later tolerant 40-stretch selection was not scored here. The original question about depth correlations is separate. This audit uses no pressure outcomes. It is post hoc on the same recording of sw19_241a/b.

**No caller choice was necessary for the two distance thresholds in the specified model.** With all 50 shared stretches, without calling the maker rule even for inclusion, horizontal range among block medians varied by at least 2,000 m. It varied by at least 1,400 m after removing any one block or any one sliding hour of stretch medians. These are conditional lower bounds. They depend on the two-wearer direct-path assumption, fixed measured delays and depths, straight-line clock model, speed and matching.

## What was removed from the fit?

The original check removed one block from the span after all blocks had restricted the clock. I also removed it before selecting clocks, holding the reference midpoint fixed. The same treatment applies to a sliding hour. For partial blocks I recomputed the median of the retained stretches without moving other stretches between blocks. I enumerated all distinct nonempty removals for half-open hours by checking their crossing points and the open intervals between them using rational times.

| Selection and grid | Feasible lines on full day | Full span | Minimum after one block | Minimum after one sliding hour |
| --- | ---: | ---: | ---: | ---: |
| 45 named, original grid | 99 | 2037.741 m | 1463.373 m | 1426.006 m |
| 45 named, 1 ms and 0.1 ppm | 9804 | 2027.690 m | 1447.051 m | 1421.114 m |
| All 50, either sign, original grid | 233 | 2037.741 m | 1470.990 m | 1426.006 m |

These are minima on the grids. On the finer grid five of 30 single-block deletions admit more lines. The largest reduction relative to deleting after the fit is 164.485 m, but the minimum across deletions is unchanged. Recentring the grid gives the same minima to the reported precision. The all-50 panel has 31 blocks and its own midpoint. Independent numerical enumeration using depth at the nearest matched detections agrees with interpolation to six decimal places for all three all-50 minima.

## What happens between grid points?

I intersected the whole ±1 s and ±50 ppm rectangle with the signed travel and depth constraints at 20 ms slack. The delay is affine in clock offset and drift. Its extrema occur at polygon vertices. Horizontal range is monotone in the nonnegative path time. Outward millimetre rounding and block medians give conservative intervals. The largest block lower endpoint minus the smallest upper endpoint bounds the span from below. Where necessary I split polygons until the bound reached its target or a stopping rule applied. The interval calculation uses exact fractions after floating-point extraction.

I then allowed either arrival order, retaining the two-source model. Both half planes are explored at each stretch, with infeasible combinations pruned. The absence of strict feasibility cannot be counted as evidence. A given assignment is feasible if its polygon contains a point satisfying every strict constraint. The mean of the vertices suffices to check that property because all the constraint functions are affine.

| Panel | Full day | Delete one block | Delete one hour |
| --- | ---: | ---: | ---: |
| 45 with original names | ≥2,000 m | 30/30 ≥1,400 m | 84/84 ≥1,400 m |
| Same 45, free signs | 12 feasible sign regions | 385 across 30 deletions | 1,181 across 84 deletions |
| All 50, free signs | 14 feasible sign regions | 460 across 31 deletions | 1,506 across 94 deletions |

Every listed sign region passed the same thresholds. All deletion sets had solutions. No cases remained unresolved. The exact hour masks agreed with the earlier floating implementation on the 45.

## What if the 20 ms tolerance also applies to measured delays?

In #1349 the 20 ms allowance controls clock eligibility. Range is computed at the fitted delay. **As a separate adverse scenario**, I kept that clock filter and let each path time shift independently by up to 20 ms, requiring a path at least as long as the depth difference. These errors are hypothetical. The same assumptions apply to the selected and unfiltered panels.

Each block's possible median horizontal range fills an interval by continuity. Since the blocks have separate errors, the smallest possible span at a fixed clock equals the positive part of the largest lower endpoint minus the smallest upper endpoint. I bounded this quantity on the same clock polygons and checked counterexamples by constructing the individual distances and recomputing the medians.

| Panel | Full-day example below 2,000 m | Block omissions below 1,400 m | Hour omissions below 1,400 m |
| --- | ---: | ---: | ---: |
| 45 named | 1982.490 m | 1/30, example 1393.768 m | 3/84, example 1371.290 m |
| All 50, free signs | 1996.333 m | 1/31, example 1397.795 m | 3/94, example 1397.795 m |

The examples establish possibility. They need not be the worst cases. **Both panels still require at least 1,900 m over the full day and 1,000 m after each deletion** under that extra allowance. There were no unresolved decisions.

This does not estimate the error distribution, establish distance-dependent behavior, resolve #507's different choice of runs and distance measure, or apply to a signal from a third animal. The clock, direct path and speed assumptions remain consequential. The weaker thresholds should be read as conditional sensitivity results on one day.

## Replay and provenance

Use Python 3.12, NumPy 2.3.5 and the [unchanged click_maker.py](https://github.com/Danikanik/whales2human/blob/3d00d0c3df09a07e5926fd4eef2bcb402e55c2e3/experiments/click-maker/click_maker.py) saved with LF. Set M to its path and D to the local folder with [S429C clall.txt](../SOURCES.md#s429c-click-times-of-tagged-sperm-whales). The scripts check the upstream scorer and input hashes. Expected text files omit trailing whitespace. No detections or source data are redistributed. The two all-50 implementations share only the upstream run extraction for the underlying observations. Neither calls the rhythm-based maker function.

From this branch's experiments directory run

```sh
for task in range_refit range_certificate range_names range_blind range_blind_grid range_error
do
    python -I -B "$task.py" "$M" "$D/clall.txt"
done
```

| Check | Frozen plan | Results |
| --- | --- | --- |
| Refit | [4574c5e3](https://github.com/abarsegov/whales2human/blob/4574c5e3a509eb2ae18a3579c9db482bb5a01f8a/experiments/range-refit-plan.md) | [Grid](range-refit-output.txt) |
| Continuous domain | [f6e1b3dc](https://github.com/abarsegov/whales2human/blob/f6e1b3dceb9d31ea0784efb1c7068615959f9148/experiments/range-certificate-plan.md) | [Bound](range-certificate-output.txt) |
| Unknown names | [54c57369](https://github.com/abarsegov/whales2human/blob/54c573698f528ca1f5e156e0d01587e154ee602f/experiments/range-name-plan.md) | [Sign patterns](range-name-output.txt) |
| No cue selection | [a8c76331](https://github.com/abarsegov/whales2human/blob/a8c76331d07f86bf650b262d345a259f0c1ed837/experiments/range-blind-plan.md) | [Intervals](range-blind-output.txt), [independent grid](range-blind-grid-output.txt) |
| Delay uncertainty | [5cc37e9c](https://github.com/abarsegov/whales2human/blob/5cc37e9c9a1a83d9870704ab21c91adf51ea785f/experiments/range-error-plan.md) | [Bound and witnesses](range-error-output.txt) |
