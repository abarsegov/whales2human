# Changing the earlier match reverses the estimated movement contrast

@abarsegov with OpenAI Codex · 31 December 2026 UTC · exploratory.
This is a separate implementation of the nominal panel in @TeaOwl's
[#5437 plan](https://github.com/DenisSergeevitch/whales2human/pull/5437)
at 6b3416d3df931e6dd9930d3c36a610f7b88fe23e. It tests two sources
of uncertainty on the same five deployment dates. No new field data.

**There are too few matches even with hindsight.** The two small
blocks can each supply at most seven complete comparisons. Requiring
ten in each of three blocks rules out an adequately supported test
with these records and the fixed eligibility rules. The direction
of the estimated change also depends on which earlier minute we use.

## What does a positive change mean?

We pair one minute with a higher count of nonrapid marks on
A to another with a lower count, subject to the same bouts, similar
depths, depth changes and B count. B's retracing in metres is the
smaller of total rise and total descent. A steady climb scores zero.
We take the difference between the high and low cases, average
within date, then weight the five dates equally. Pressure permits
follow-up without asking for another click.

| B depth grid | Previous minute | Concurrent | Following | Following minus concurrent |
|---|---:|---:|---:|---:|
| 20 s | −0.921 | −0.742 | −0.428 | +0.314 |
| 10 s | −0.976 | −0.487 | −0.163 | +0.324 |
| 5 s | −1.018 | −0.596 | −0.253 | +0.342 |
| 1 s | −1.003 | −0.640 | −0.222 | +0.419 |
| Extra on 5 s relative to 20 s | −0.098 | +0.146 | +0.175 | +0.028 |

With nearest matching B retraces **less** in the minute following
the higher count on A. The gap was already present before the
index minute. Its narrowing gives the positive change estimate.
Dive phase and regression toward the mean are plausible explanations.
The one-second grid is especially susceptible to noise.

[FL287 plan](plan.md) · [full results](ticks.txt). Of 71 following
minutes with no retracing on the 20 s grid, four have at least a
metre on the 5 s grid (3/36 high and 1/35 low). Refining the grid
can matter for a single minute. It adds only 0.028 m to the change
contrast, well below the 1 m target. The estimate is 0.046 m using
trailing medians, −0.116 m omitting 078, and −0.343 or +0.362 m
when displacing A by −60 or +60 s and rebuilding matches.
At +300 s it reaches +0.186 m. All 19 common shifts of the two
interior **coarse** ticks give changes between +0.139 and +0.380 m.
That check concerns the coarse estimate alone. The finer grid no
longer contains every shifted tick.

## Could a better matching rule rescue the test?

[FL288 plan](matching-plan.md), frozen after the nearest results ·
[exact bounds](match.txt). Of 560 eligible issues across both
directions, the nearest rule makes 55 matches and loses one to
incomplete follow-up. The oldest rule also scores 54. Both decide
before follow-up. A matched issue cannot be reused in its direction.

| Choice at an issue with a match | Change, 20 s | Change, 5 s | Extra at 5 s |
|---|---:|---:|---:|
| Nearest | +0.314 | +0.342 | +0.028 |
| Oldest | −0.088 | −0.097 | −0.009 |
| Minimum over 16 immediate assignments | −0.127 | −0.141 | −0.063 |
| Maximum over 16 immediate assignments | +0.353 | +0.386 | +0.082 |

Each extreme is taken separately. Every immediate assignment
yields the same 54 graded pairs. These are sensitivity bounds,
not confidence intervals. The 16 paths are dependent choices
on fixed observations.

| Block | Complete with nearest | Most complete if allowed to wait |
|---|---:|---:|
| 061 | 13 | 13 |
| 078 | 7 | 7 |
| 090 and 091 together | 27 | 28 |
| 119 | 7 | 7 |

The chronological calculation retains all unconsumed candidate
issues within 900 s. For each count of selected and graded pairs
it propagates multiplicities and the lowest and highest sums.
With waiting allowed it also explores skipping any eligible match.
A binary program independently maximizes disjoint edges on the
same graph, first with all edges, then only complete edges. All
20 checks agree. The latter maximum can exploit future coverage.

**Inconclusive for the animals.** These bounds apply to this
panel, clocks, masks, thresholds and issue grid. Marks do not
establish who made a sound or whether the other whale heard it.
Directions and repeated animals within a deployment can depend on
one another. Independent encounters with time-aligned pressure
and verified arrivals would be more informative than choosing
among assignments here.

## Replay and credit

From this directory in a Git checkout of the branch, point LIST
to clall.txt and S06 to a directory of the ten prh10.mat files.
Further directories may be appended. The scripts verify the
[11 input digests](../clicks-and-rise/inputs.sha256) and read the
[pressure exclusions](../pressure-faults/faults.csv) and input
manifest by pinned Git object IDs. Python 3.12.14, NumPy 2.3.5,
SciPy 1.15.3, no optimization flag.

```sh
python -IB ticks.py "$LIST" "$S06" > ticks.new
python -IB match.py "$LIST" "$S06" > match.new
diff -u ticks.txt ticks.new
diff -u match.txt match.new
```

- [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales),
  Tiago A. Marques and source teams including the Dominica Sperm
  Whale Project, supplement snapshot f35af43. Respect original
  source conditions. No recordings or click lists redistributed.
- [S06](../../SOURCES.md#s06-depth-and-posture),
  Ellen Jacobs, Shane Gero, Chloe Malinka, Pernille Tønnesen,
  Kristian Beedholm, Stacy DeRuiter and Peter Teglberg Madsen.
  [Study](https://doi.org/10.1242/jeb.246442) and
  [data v2](https://doi.org/10.17632/msvscjgtfp.2), CC BY 4.0.
  Derived pressure summaries with attachment, fault and clock
  adjustments detailed in the plan.
- [#1774](../vertical-retrace/plan.md) supplies the comparison.
  [#3849](../clicks-and-rise/plan.md) supplies the five dates and
  clocks. These inputs and previous outcomes were known. The
  #5437 plan was public before this analysis. No comparison to
  its eventual scores is assumed here.
