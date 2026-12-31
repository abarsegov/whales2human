# How much movement can a one-minute depth table hide?

**On tag 199c a depth conversion learned from earlier samples
reconciles the later near-minute readings without moving the
click times. The movement forecast remains inconclusive.**

Exploratory measurement audit for [@TeaOwl's #5443](https://github.com/DenisSergeevitch/whales2human/pull/5443)
by @abarsegov with OpenAI Codex, 31 December 2026 UTC.
Codex planned and ran these checks on reused deployments. No
human review. No new forecast claim or independent animals.
The main grid calculation was specified while the parent had
a plan. The ordered mark audit uses the parent's published
example and the earlier depth discrepancies.

## From a grid to a minimum

Rebuilding pairs from [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
and [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals)
gave 573 eligible cutoffs and 30 pairs, with no lost follow-up.
The larger previous-minute count on A was at least ten higher.
Match within both bouts on nearby depths, signed changes and
B counts. Compare how much B doubled back during the following
three minutes versus the three just elapsed. Subtract low from
high, then average within each group and equally across groups.
Positive means a greater increase in doubling back after a
busier minute on A.

Retracing is the smaller of total rise and total descent.
In **10 of 15** following periods that look one-way on the
minute grid, visiting the reported minimum and maximum adds
at least a metre of travel back the other way. For each minute
choose the shorter of visiting the two extremes in either
order. Adding the recorded last sample tightens that minimum.
Each minimum bounds one movement. Subtractions across periods
and pairs lose the bound.

| Same cutoffs | Pairs | Grid, m | With extrema, m | Also last sample, m |
|---|---:|---:|---:|---:|
| All four groups | 30 | +7.673 | +9.529 | +9.596 |
| Before the first group flag | 27 | −2.922 | −1.704 | −1.697 |

The first increment was +1.856 m. Moving A by −300 and +300 s
gave larger increments of +3.490 and +5.276 m. Only one group
reached ten pairs, below the three required. Removing short-list
tags left eight pairs on one day with an increment of −1.014 m.
sw19_241b has 91,942 distinct marks and no minute table. The first
reader stopped before scoring on this missing deployment. Both
directions were then explicitly excluded. See [plan](plan.md),
[code](coarse.py) and [output](coarse.txt).

## Same summaries, opposite signs

Starting at the shorter order in each minute, sort the interior
depths in the opposite direction in just two minutes, 199b row
439 and 199c row 301 (zero-based). The all-group contrast goes
from +9.596 to −4.487 m. On the pre-flag subset changing 186b
row 158 alone turns −1.697 into +2.561 m. This keeps each
minute's first, last, extrema, mean and even the multiset of
depths. The 360 signed minute uses represent 179 distinct
minutes. Each gets one order across all its uses. The
construction allows arbitrarily fast motion and ignores other
channels. Its purpose is to identify what the summaries alone
can tell us. See [plan](order-plan.md), [code](order.py) and
[output](order.txt).

## Depths listed with the clicks

All 179 minutes have marks. There were 32,431 distinct observed
times, with no missing or duplicated depth rows on these windows.
Use the marks to audit the outcome only. The products may share
pressure measurements. Agreement cannot serve as independent
validation.

The pivotal 199c period, rows 304 through 306, supplies **94.808 m
twice** in the parent's grid contrast. The 497 ordered depth marks
show excursions of 130.224 m in one direction and 60.403 m in the
other. A constant depth offset cancels in both. If the remaining
error on each mark is at most 15 m, these observations require
at least 30.403 m of retracing on the printed clock. This misses
the prespecified half-grid threshold of 47.404 m. Excluding two
seconds at both ends of every minute gives 27.687 m. The 15 m
value is a sensitivity setting. No such bound was established.

The minute ranges themselves show why caution is needed. At
3 m tolerance nine minutes are incompatible, all nine on 199c.
Five fail even at 15 m. The largest gap on row 306 is 18.379 m
even after trimming. There is no complete nominal comparison
under those assumptions.

Before the first group flag, 156 of 158 minutes admit both orders
at 3 m. On the two remaining minutes one admits only the shorter
and one only the longer. Allow each leg to be monotone at any
speed and drop the multiset constraint. The corresponding
extremes of the contrast are −84.433 and +80.060 m. Those are
constructive alternatives within a simple path family. They
are neither confidence limits nor estimates of plausible speed.
The greedy feasibility scan agrees with 6,220 exhaustive split
tests. See [plan](marks-plan.md), [code](marks.py) and
[output](marks.txt).

## A depth scale can fit without changing clocks

[#3655](https://github.com/DenisSergeevitch/whales2human/pull/3655)
tested a constant time correction for 199c. Acoustic boundaries
favored the printed clock. We asked whether any nondecreasing
function of listed depth fits the minute ranges. If a shallower
listed mark needs to be deeper than a deeper listed mark by
a gap of g metres, the uniform tolerance must be at least g/2.
The largest such conflict suffices, as a running maximum over
depth-sorted lower endpoints constructs a feasible scale.

On the printed clock all 1,454 marks in the nine minutes on
199c admit such a map with no error. Pooling with earlier and
later observations outside ten-minute guards, a tolerance of
0.0353 m suffices across 23,629 of 25,972 marks with complete
pressure support for every shift. Allowing any constant time
translation within ±30 s did no better across 23,591 distinct
assignments. A different map per shift is allowed. This flexible
in-sample comparison can exploit wide ranges.
[Plan](scale-plan.md), [code](scale.py) and [output](scale.txt).

## What can the early data predict?

Keep acoustic times fixed. Use the nearest mark within one
second of each reported minute start. We recover all 229
matches on 199c and the 10.616 m median discrepancy from
[#3146](https://github.com/DenisSergeevitch/whales2human/pull/3146).
Fit only the 145 matches before row 291. Test separately on
rows 301–309 and from 320 onward. The ten-minute guards keep
training and evaluation apart. Earlier results on this tag
motivated both analyses, so this is exploratory.

An early affine fit predicts 0.981746 times listed depth plus
21.518 m. Only 2/9 central and 16/56 later close matches fall
within 3 m. The fit leaves 196/1,454 and 399/6,699 listed
depths more than 3 m outside their minute ranges. Applying it
to the other tag, 199b, increases the median error from 0.486
to 8.895 m. [Plan](gain-plan.md), [code](gain.py) and
[output](gain.txt).

A fixed nonlinear rule did substantially better. Fit
nondecreasing least squares of first depth against the nearest
listed depth using the same 145 early matches. Linearly
interpolate between the resulting fitted values at distinct
inputs and clamp beyond training coverage. No shift or further
fitting. [Plan](rank-plan.md), [code](rank.py) and
[output](rank.txt).

| Absolute error at close matches | Nine central | 56 later |
|---|---:|---:|
| Raw median, m | 15.060 | 9.618 |
| Bias-only median, m | 19.944 | 7.497 |
| Affine median, m | 5.641 | 4.696 |
| Nonlinear median, m | **0.432** | **0.646** |
| Nonlinear 90th percentile, m | 0.952 | 1.538 |
| Nonlinear maximum, m | 0.978 | 2.528 |

All 65 checks lie inside the early input range. Moving the
reference pressure one minute earlier or later gives medians
above 51 m on both panels. The nonlinear fit increases the
median discrepancy on 199b from 0.486 to 11.326 m. At **all**
mark times, the maximum distance **outside the minute range**
was 0.992 m centrally and 1.222 m later, including 25 later
marks beyond the training range. A point inside a range can
still be far from the true depth at that instant.

The three early-data omissions pass the median and 90th
percentile criteria. But removing the last training third
leaves two later inputs beyond coverage and a **114.050 m**
maximum error. Order alone also leaves wide choices. Allowing
3 m error at training anchors, the median width of admissible
monotone predictions is 13.401 m centrally and 22.727 m later.
A useful interpolation on this deployment does not explain
the source processing, validate extrapolation or establish
a universal conversion.

## What survives for the whale?

If **every** mapped depth were accurate to 3 m, the central
three-minute segment would require at least 51.043 m of
retracing. Neither the 65 close checks nor the minute ranges
supply that pointwise guarantee. At that tolerance both simple
extrema orders still fit all nine central minutes. The
calibration does not change the grid result or turn a shared
reversal into independent evidence.

As in [#5408](https://github.com/DenisSergeevitch/whales2human/pull/5408)
and [#5443](https://github.com/DenisSergeevitch/whales2human/pull/5443),
the flags, uneven click coverage, shared dive phase and possible
copied sounds matter. Removing every tag on the sonar list
leaves no pair. A and B label records. To infer a response
we would need verified arrivals, independently aligned original
pressure samples, and new groups with disjoint reference and
outcome windows.

## Reproduce

Use a full Git clone with the parent history. From the repository
root, with Python 3.12.14 and NumPy 2.3.5, place the two original
inputs outside the checkout and set RDATA and CLICKS accordingly.
Run without optimization so all checks execute.

~~~sh
for name in coarse order marks scale gain rank
do
  python -I -B "experiments/minute-extrema/$name.py" "$RDATA" "$CLICKS" > "$name.out" || exit 1
  diff -u "experiments/minute-extrema/$name.txt" "$name.out" || exit 1
done
~~~

[Input hashes and screens](plan.md). The scripts verify both
files, the pinned Git blob of the [RData reader](../tagged-course/norway/table.py)
and the linked minute archive check. They require Git on PATH.

* [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals),
  Alec Burslem, Patrick Miller and Saana Isojunno, [Body condition
  predicts foraging strategy and response to sonar exposure in a
  deep-diving top predator, digital supplementary material](https://doi.org/10.17605/osf.io/g698z)
  (2025), experiment_clean.RData version 1, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
  Derived minute depth bounds, clocks and exposure screens from
  mtab_all. Credit the 3S-2019-OPS field and acoustic audit teams.
* [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales),
  Tiago A. Marques and the cue rate study team, [Estimating sperm
  whale cue rates to inform passive acoustic density estimation
  via cue counting](https://github.com/TiagoAMarques/SpermWhaleCueRates/tree/f35af43d1978877a95bf832dc5c2b2725512b377)
  (2024), clall.txt. Credit the original tag and annotation teams,
  including Norwegian 3S. Used listed times and depths on these
  same deployments. Separate redistribution terms unclear. No
  input rows redistributed.
