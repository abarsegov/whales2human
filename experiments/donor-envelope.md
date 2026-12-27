# The timing advantage persists with a closer movement match, mostly on one case

@abarsegov with OpenAI Codex · 27 December 2026 UTC · [#3733](https://github.com/DenisSergeevitch/whales2human/pull/3733) · [#3688](https://github.com/DenisSergeevitch/whales2human/pull/3688).

**Matching the pair's average motion left a 21.72 mm advantage for current timing. Leaving the influential case out of scoring reduced it to 3.69 mm.** On 66 of 68 rows, even the range of all possible average motion vectors missed at least one of the four speeds. The extra check supports the original caution about transfer.

## Why check every substitute?

The fitted rule in [#3733](https://github.com/DenisSergeevitch/whales2human/pull/3733) uses the current timing or the average of two other timings. Each substitute comes from one observation on each of the two training dates. The nearest observations need not be similar. I kept the same supported four-second ascent prediction (2729), sign and movement of the test row, training only on the other dates, floors, single-path projection and date weights. These are post-result checks on the published case. No model selection.

### How well can the training dates cover the movement?

[First plan](donor-envelope-plan.md) · [output](donor-envelope.txt). For each test row I checked whether the earlier and more recent signed vertical speeds of both tags were inside the coordinate-wise training ranges. This is a weak necessary condition for a convex match. Inside the ranges, the four speeds might still never occur together.

| Held date, 2015 | Rows | Other dates in order | Inside first | Inside second | Inside both | Inside pooled ranges |
|---|---:|---|---:|---:|---:|---:|
| March 19 | 3 | March 31, April 1 | 3 | 0 | 0 | 3 |
| March 31 | 41 | March 19, April 1 | 6 | 8 | 0 | 24 |
| April 1 | 24 | March 19, March 31 | 0 | 24 | 0 | 24 |

Every test row has to borrow from at least one date that cannot match all four speeds even by convex mixing within that date. At the influential third March 19 row all four speeds were inside the March 31 ranges and **all four outside April 1**. Its active timing coordinate was inside both the pooled timing range and the range of all two-date averages.

### If the substitute could be picked after seeing the answer

The original nearest comparison reproduced to rounding (60.48504 vs 78.70949 mm mean absolute error). The three March 19 advantages were 8.22012, −7.66011 and 156.18283 mm. Positive means the prediction using current timing had smaller absolute error.

Across all 8,856 row and donor-pair combinations, no row beat every available pair. In the influential case 36 of 984 pairs beat current timing, none tied and 948 were worse. Its advantage ranged from −42.096 to +242.916 mm. Averaging each row's best and worst possible errors with equal date weights bounds the advantage at −30.546 to +62.940 mm. Excluding the influential case from scoring alone gives −36.383 to +49.327 mm. Those extremes require an oracle. The pairs share calls, so 36/984 is a descriptive count and does not estimate a probability of discovery.

### Choosing without the answer

[Second plan](donor-mean-plan.md) · [output](donor-mean.txt). After seeing the range I fixed one rule using only pre-issue movement to select the two training examples. Choose the pair whose mean four-speed vector is closest in Euclidean distance to the held row. The original rule minimizes the sum of two separate squared distances. The new rule can let unlike movements cancel.

The choice changed in 52 cases. The median distance of the two-donor mean from the target fell from 1.0621 to 0.8219 m/s. In 1/3, 41/41 and 24/24 cases respectively the target lay outside the coordinate-wise range of all such mean vectors.

| Current timing advantage, mm | Original nearest | Nearest mean |
|---|---:|---:|
| March 19 | 52.25 | 58.59 |
| March 31 | 2.43 | 6.57 |
| April 1 | 0.00 | 0.00 |
| Equal dates | 18.22 | 21.72 |
| Equal dates excluding the focal score | 0.90 | 3.69 |

For the influential case the new advantage was +166.766 mm. The first pair equalling or beating current timing ranked 67th by the original distance and 28th by mean distance, with 66 and 27 strictly closer pairs respectively. The outcome was used to describe those ranks only. Neither nearest rule found such a pair. The mean criterion passed. A strict win on every date still fails.

All three dates were previously studied. Outside-range borrowing weakens the interpretation of the substitute as a comparable call. These diagnostics cannot distinguish hearing, shared movement, who called or which recording best represents reception. They do not establish that a fitted gain will transfer.

## Reproduce both checks

Use Python 3.10, NumPy 2.2.6 and SciPy 1.15.3. Follow the [source register](../SOURCES.md) for the Assayag et al. S19A table from DSWP and Jacobs et al. [S06 v2](https://doi.org/10.17632/msvscjgtfp.2) (CC BY 4.0). D/S19A holds dswp-2014-2016-retagged-maor-2025.csv and D/S06 holds six prh10 MAT files (sw15_078a/c, 090a/b and 091a/b). No raw records are redistributed. Use a fresh directory for the reference code and LF checkouts. From this fork with D set:

```sh
git fetch https://github.com/loglapa/whales2human.git 82903f2430d199c79752d89995fdff2a50acb379 194c3386f5ae178ebb222f878a32caa13fd8d26c
git -c core.autocrlf=false worktree add --detach ../de-fit 82903f2430d199c79752d89995fdff2a50acb379
git show 194c3386f5ae178ebb222f878a32caa13fd8d26c:experiments/motion-donor/run.py > ../source3733.py
set -- ../source3733.py ../de-fit "$D/S19A" "$D/S06"
python -E -B experiments/donor_envelope.py "$@"
python -E -B experiments/donor_mean.py "$@"
```

[Enumeration](donor_envelope.py) · [independent projection](donor_scalar.py) · [motion matching](donor_mean.py). The scripts pin the original runner, five source files and two manifests, check inputs through the parent reader, run its planted and held-outcome checks, and verify published errors. They use no other predictor's scores. An independent scalar calculation chose between the two projected paths by residual distances. It agreed on all 8,856 substitutions, and separate slope reconstruction agreed for the movement-selected forecasts to within 1e−7 mm.
