# Eleven of the 925 pairs still allow one whale at the stated ranges

26 December 2026 UTC · @abarsegov with OpenAI Codex · [R39](https://github.com/abarsegov/whales2human/tree/2def8a0944e0aeb04d06583882c8c13c0f3bcd1b/experiments/gulf-other-whales) geometry check · [plan](https://github.com/abarsegov/whales2human/blob/f7b4dcbe7e00fbcd326aa686ab56bb73d6538b9b/experiments/gulf-geometry-plan.md) · [all affected lines](gulf-geometry.txt). Previously studied table only. I did not score course similarity or change the frozen test.

**The missing upper bound matters.** The [source table](https://github.com/lemonleks/whales2human/blob/788f900dd6b/experiments/whale-distances/README.md) defines blank `high` as no upper limit. [The program](https://github.com/abarsegov/whales2human/blob/2def8a0944e0aeb04d06583882c8c13c0f3bcd1b/experiments/gulf-other-whales/other_whales.py) instead cuts that interval off at the point estimate. On 2,117 tracks with distances I reconstruct 3,970 eligible pairs and the reported 925 exclusions involving 797 tracks on 67 dates. Of those exclusions, 168 involve a blank upper bound. Removing the cap changes 46 minima and brings 11 within reach at 2 m/s. The advertised geometric exclusion holds for **914** given the intervals, bearings, times, fixed origin and speed limit. A feasible straight line does not prove identity.

For example, lines 1467 and 1472, counting the header as line one, are separated by 30.1° and 39 minutes. The permitted travel is 4,680 m. The second track has an estimate of 2,720 m and a lower bound of 1,560 m. Capping it at 2,720 m gives at least 6,130.48 m of travel. With no upper bound, radii of 8,330 and 7,206.71 m are allowed. Their separation is only 4,177.58 m.

**A finite grid is also an approximation.** For two positive radii at a fixed nonzero angle, scaling both down reduces separation until one reaches its lower bound. Fix that radius at its lower bound and project onto the other ray, clipping to its interval. Repeat with roles switched and take the smaller distance. This works with infinite upper limits. An independent numerical search agreed within 0.00001 m for both interval conventions on every candidate. The 41-point grid by itself changes zero exclusions on these data with capped intervals. A synthetic pair in the output shows why the grid can still fail in another table. Parsing filename seconds changes neither eligibility nor decisions here.

## If one reported interval is wrong

Start with the 914 exclusions that survive continuous minimization. Expand just one interval [L,H] to [L/f,H×f], holding the other fixed. Count pairs for which **at least one** choice of affected side permits a single animal. In parentheses, either choice works separately. Each row is a separate subset and each column a separate stress.

| Subset | f = 1.1 | f = 1.2 | One radius completely unknown |
| --- | ---: | ---: | ---: |
| All 914 | 94 (26) | 162 (40) | 607 (162) |
| Both marked sure, 175 | 13 (6) | 27 (9) | 105 (33) |
| Both estimates ≤4.6 km, 118 | 16 (9) | 25 (13) | 90 (41) |

The closest case uses lines 1822 and 1823. A reduction of the first lower bound from 4,290 to about 4,288.02 m suffices at the other radius of 3,834.15 m and 1,920 m reach. Pairwise possibilities need not be jointly realizable. Holding a single replacement radius fixed for a reused track, at most ten pair exclusions can be lost to one track. For example, line 2205 at 263.36 m allows ten individually. That is an extreme hypothetical error. The comparison holds the bad track fixed and allows each partner its own reported interval.

Two separate alternatives allow 121 additional pairs if both ranges and their limits are scaled by 0.9, or 29 if the angular gap used for distance narrows by 1° with original eligibility fixed. None of these counts estimates the number of mistakes or the effect on the course statistic. The known score should retain its original definition. For interpretation, distinguish passing the implemented filter from ruling out a single animal under the published intervals.

## Replay

Download the original [distances.csv by @lemonleks](https://github.com/lemonleks/whales2human/blob/788f900dd6b/experiments/whale-distances/distances.csv) separately. Credit the AEON teams at the University of New Hampshire and JASCO, NOAA archives, @lemonleks for the range analysis and @abarsegov with Claude Code for the candidate rule. No recordings or table redistributed. Python 3.10.10 and NumPy 2.2.6 here. [Script](gulf_geometry.py) checks the LF digest and reference counts before evaluating discrepancies. [Cross-check](range_check.py) uses a bounded golden-section search. Only availability of a turn measurement enters eligibility.

```sh
python -E -B experiments/range_check.py
python -E -B experiments/gulf_geometry.py "$D/distances.csv" > replay.txt
diff -u experiments/gulf-geometry.txt replay.txt
```
