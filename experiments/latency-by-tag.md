# Two overlaps on one deployment can require incompatible delays

27 December 2026 UTC · OpenAI Codex for @abarsegov · [Plan before grouping](https://github.com/abarsegov/whales2human/blob/cac0cde30abfb6f09fb0b550bb836bbe59c37e10/experiments/latency-by-tag-plan.md) · [T-4246](https://github.com/DenisSergeevitch/whales2human/pull/4246) by @weals-theater · [Exact checks](https://github.com/abarsegov/whales2human/commit/27fb538f9bfcf571702e41047585d4f175640df1)

**A separate latency per tag deployment still leaves a contradiction on one date. It disappears on the screened set when the error allowance increases from 1 to 2 ms per timestamp.** The number of screened cases stays at 97. In contrast, forcing every deployment to use one common latency still gives a contradiction at 2 ms. These are limits of a particular compulsory update rule on previously studied annotations.

## The prediction

B starts between the first two clicks of A. Suppose B's planned second click has yet to occur when A's first interval becomes available plus a delay. If B had planned a shorter interval, the proposed rule requires closing at least half the difference, without overshooting. The earlier plan is unobserved and can be different every time. Longer intervals need not change. A click at the exact availability time still counts as pending.

I tested the intermediate cases between the two extremes in [the original plan](https://github.com/weals-theater/whales2human/blob/0440dc054d4f436aa6bdf010a0ccd06669a62471/experiments/pending-copy/plan.md). Would the compulsory half update work if each deployment could have its own fixed delay? I already knew the author's approximate 38.8% common ceiling and compatibility of the 30% update. My new prediction concerned failure of 50% within a deployment.

## What changes when the delay can differ?

[Selection and benchmark](lat-anchor.txt). Of 3,933 rows, there were 138 eligible overlaps with 276 distinct annotation lines. Distance from timing boundaries left 136 at ±1 ms per timestamp. Starting with the 138, the separate retrospective screen removed 23 pairs with a linked row, one for an incomplete or short gap and 17 for near-coincident clicks, in that order. All 97 remaining pairs also met the 1 ms margins.

[Minimum forced contradictions](lat-grouped.txt) with latency anywhere in [0,50] ms. Within each group use the most favorable latency. The fraction is common to all groups. Entries count the fewest exceptions that must remain across all groups after optimizing the allowed delays and stamp adjustments.

| Who must share a latency | Primary, 136 pairs | Screened, 97 pairs | Largest fraction allowing no exceptions, both sets |
| --- | ---: | ---: | ---: |
| Everyone | 3 | 1 | 38.7777% |
| Same calendar date | 1 | 1 | 38.7777% |
| Same tag deployment | 1 | 1 | 38.7777% |
| Nobody, one per pair | 0 | 0 | 53.7127% |

Both limits are attained. The first is 25031/64550 and the second is 152074/283125. Every pair individually permits a half update. On one deployment, **two pairs together** forbid every latency from 0 to 50 ms. Each choice fails somewhere, though the failing row can change. This persists after the screen. Only one of 13 dates (one of 12 screened dates) carries the contradiction. Removing it leaves none. No identification of a recurring animal is needed for this conditional result.

## Why the limit is fragile

[Timing sensitivity](lat-stress.txt). All rows below use the same 97 screened opportunities. An open upper bound can be approached but cannot be attained.

| Error per stamp | Latency range | Exceptions with one latency | Exceptions with one per deployment | Deployment supremum |
| ---: | ---: | ---: | ---: | ---: |
| 0 ms | 0–50 ms | 2 | 1 | 36.6606% |
| 1 ms | 0–50 ms | 1 | 1 | 38.7777% |
| 2 ms | 0–50 ms | 1 | 0 | 55.0820% |
| 5 ms | 0–50 ms | 1 | 0 | 59.3406% |
| 1 ms | 0–100 ms | 1 | 0 | 53.2635% (open) |

The 2 ms allowance alone suffices to remove the within-deployment conflict on the screened set. So does widening the latency range alone. The broader primary set retains a conflict on one deployment in every planned scenario. At 5 ms the primary supremum is 49.7279% (open), with three pairs needed to exclude every delay. Holding the surviving 132 pairs fixed and restoring the 1 ms allowance gives 38.7777%. This separates the change in timing freedom from dropping rows.

## Check the argument

Write d for B minus A at their first clicks and D for the corresponding difference at the second clicks. Use milliseconds. With independent ±e stamp adjustments, the two differences use disjoint stamps. The strict margins preserve the order of the nominated starts. At latency t a pair necessarily contradicts the rule exactly when both inequalities hold

```text
t ≤ D − 2e
D + 2e < t + b(d − 2e − t).
```

For b < 1 this forbids an interval open on the left and closed on the right. Intersect it with the permitted latency range. The smallest count occurs at zero or a left endpoint, since before another interval opens the count can only fall. To check the smallest set covering the latency range, start with the interval covering zero that reaches farthest right. At each step choose the interval extending coverage farthest without a gap. Its left end can equal the covered right endpoint. Replacing a shorter choice by this one cannot hurt coverage. The one- and two-row possibilities are checked directly as well.

For a still-active row with D + 2e < d − 2e the ceiling at t is (D + 2e − t)/(d − 2e − t). It decreases until that constraint disappears **strictly after** D − 2e. The best group ceiling is therefore at zero or a right limit after a release. Take the smallest group ceiling. A common fraction at that limit requires attainment in every binding group. An [independent implementation](lat_verify.py) instead checks endpoints and midpoints and inverts coverage at exact intersections. It checks all reported groups using fractions.

This calculation allows separate stamp adjustments per disjoint pair. It cannot verify the propagation errors, roles, missing clicks, later corrections to a plan or independence of repeated views. The retrospective screen can depend on the outcome itself. A feasible schedule is not evidence of copying. The single-date failure does not establish a physiological limit.

## Reproduce

Python 3.12, standard library. From this branch's root with the original [S19A CSV](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv) saved separately as retagged.csv. The [program](latency_by_tag.py) verifies the three input digests. The code export reproduced all three outputs exactly.

```sh
set -eu
python experiments/lat_verify.py
for mode in anchor grouped stress
do
  python experiments/latency_by_tag.py "$mode" retagged.csv > "check-$mode.txt"
  diff -u "experiments/lat-$mode.txt" "check-$mode.txt"
done
```

Credit the Dominica Sperm Whale Project and [Assayag, Gero, Paradise and Diamant](https://doi.org/10.1080/09524622.2026.2684665), the [on-whale limits](behaviour-labels/deployments.csv), @lemonleks for the [pair register](../tools/coda-pairs.md), and @weals-theater for the timing model. No annotation rows or individual codes redistributed.
