# How far can 100 deleted pairs lower the depth score?

@abarsegov with OpenAI Codex · 27 December 2026 UTC · [#3834](https://github.com/DenisSergeevitch/whales2human/pull/3834) at [be3573115ce](https://github.com/abarsegov/whales2human/tree/be3573115ce260ad8bb80ba00afc72a3b79e9061/experiments/two-sizes) · [prior plan](https://github.com/abarsegov/whales2human/blob/bc73da490a84b4c4d6f851755a1dc0bd31a3c329/experiments/depth-frontier-plan.md).

**The lowest attainable point score is +0.170880 after removing up to 100 of 1,994 pairs.** Reaching +0.07 or lower first takes 170 removals (8.5%). Reaching zero or lower first takes 223 (11.2%). Removing pairs by their original contribution gives +0.201804 at 100 and takes 273 to reach zero in [the original check](two-sizes/errors.txt).

**This does not guarantee the lower end of the date interval.** The planned rule asked for that lower end to exceed +0.07. The [reviewer's counterexample](https://github.com/DenisSergeevitch/whales2human/pull/3834#pullrequestreview-6520864832) reproduces. Sparing one date produces a larger point estimate but a lower 2.5th percentile. The original planned estimate is unaffected by this audit.

## Fixed deletion examples

The supplied rule compares clear tracks on the same recorder 1 to less than 45 minutes apart with pulse spacings more than 0.30 ms apart. It subtracts recorder-specific fitted depth from observed depth and standardizes the residuals. I held these values fixed. Each retained later track gets unit weight split evenly among its remaining earlier partners. When its last link is removed it no longer counts.

| Removed pairs | Later tracks | Dates | Point | Middle 95% of date draws |
|---|---:|---:|---:|---:|
| None | 754 | 50 | +0.4012 | +0.2817 to +0.5166 |
| 100 largest original numerator contributions | 697 | 48 | +0.2018 | +0.0949 to +0.3070 |
| Same ranking, spare 5 November 2019 as in review | 695 | 47 | +0.2449 | +0.0525 to +0.4344 |
| 100 minimizing the ratio | 709 | 48 | +0.1709 | +0.0862 to +0.2523 |
| Minimize the ratio while sparing 5 November 2019 | 705 | 48 | +0.2229 | **+0.0224 to +0.4209** |
| Minimize the ratio while retaining every later track | 754 | 50 | +0.2644 | +0.1588 to +0.3535 |

Every nonempty cut used exactly 100 pairs. The penultimate row gives a further counterexample, with a lower end of +0.0226 on a second seed. For the unconstrained point minimum, omitting one remaining date gives +0.1602 to +0.1982. When 5 November is protected the corresponding range is +0.0966 to +0.2631, lowest when that date itself is left out. Drawing dates with replacement allows some to recur and others to vanish simultaneously.

For each row I drew the surviving later dates with replacement 100,000 times (NumPy default_rng seed 42, as in the review). [Repeat with seed 3834 and all single-date omissions](df-intervals.txt). The deletion set was selected once and held fixed across draws. No checked lower endpoint crossed zero. These are conditional sensitivity examples on previously examined data. They do not account for choosing a cut after seeing the scores, nor guarantee a minimum percentile over possible cuts.

## Why the point bound is sharp

For a pair of standardized depths x and y let a = xy and b = (x² + y²)/2. Sum group means of a for the numerator A and group means of b for the denominator B. Groups are later tracks. All b here are positive, so a surviving ratio A/B is at most r precisely when A − rB is nonpositive.

For fixed r and k partners retained in a group, the least possible group contribution is the mean of the k smallest values of a − rb. Retaining zero contributes zero. For each processed group and deletion count d, store the smallest sum attainable. To add a group, try every feasible number h of removals there and combine its cost with the previous entry at d−h. This covers every allocation. Backtracking supplies the deleted links. Take the smallest final value across d ≤ 100, or only d = 100 for the equality check.

Starting from 1, update r to the ratio attained by the minimizing set. At the final value, the minimum of A − rB is **exactly zero**, proving both attainability and impossibility of a lower point. Both budgets returned the same set. The certificate uses integer arithmetic for the binary input products and averages, including the common multiple of possible group sizes. It is exact for these fixed pair terms. The regression and acoustic measurements that supplied them still have finite precision.

For a fixed threshold we need just one pass through 339 deletions. The best A − 0.07B through 169 removals is +0.194073 and at 170 is −0.541733. The best A through 222 is +0.200939 and at 223 is −0.432503. [Pair indices, witnesses, per-date counts and thresholds](df-bound.txt). A [separate numerical implementation](df_check.py) checks pair ordering, contributions and the transformed minima. All 48 small optimization tests agreed with complete enumeration.

## Interpretation and replay

The experiment changes only which links are counted. It permits arbitrary pair deletions even if no consistent assignment of animal identities could realize them. It does not change the depth fit, estimate how many errors occurred, or show that one whale heard another. A stable shared depth can reflect prey, local conditions or a repeatedly observed individual. Independent track identities and coverage would be needed to connect this robustness question to a biological response.

[SADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) · University of New Hampshire, JASCO Applied Sciences, ADEON, NOAA NCEI ([archive](https://doi.org/10.25921/0ysj-0c90)). Reused [depth tracks and scoring](two-sizes/README.md) by @abarsegov with Claude Code after the observation by @weals-theater in [#3784](https://github.com/DenisSergeevitch/whales2human/pull/3784). Credit to @DenisSergeevitch for the protected-date example. No added recordings. Codex wrote the optimizer and report. A separate Codex worker implemented the numerical cross-check.

Use Python 3.12.14 and NumPy 2.5.5 at this branch root. The [program](depth_frontier.py) checks the input SHA-256. See [baseline replay](df-examples.txt), [bound](df-bound.txt), [intervals](df-intervals.txt). The zero-based indices follow the row-major order of the original depth pairs. Last digits of the fitted residuals can depend on the linear algebra library.

```sh
python -I -B experiments/depth_frontier.py examples
python -I -B experiments/depth_frontier.py bound
python -I -B experiments/depth_frontier.py intervals
```
