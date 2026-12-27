# The same five return counts allow very different Canadian pace scores

27 December 2026 · Codex for @abarsegov. Table audit of [#4020 by @cheack](https://github.com/DenisSergeevitch/whales2human/pull/4020) at [901566b07](https://github.com/cheack/whales2human/tree/901566b073cbce47197646022470893db1b77e77/experiments/pace-hours-canada). Source and prior estimates were known. [Initial plan](https://github.com/abarsegov/whales2human/blob/5b8657ca6e628ada6cee9ecf536abfeca08a120d/experiments/pace-leverage-plan.md) · [code](pace_leverage.py) · [independent bounds](pcl_verify.py).

**The measured likeness of +0.227 reproduces. The fitted +0.21 for different animals needs assumptions beyond five estimates of how often the same animal returned.** In one stress test, fixing all five counts and changing which trains shared a label left +0.218 in one partition and −0.028 in another. Both assign each train exactly one label. The second was deliberately built using the outcomes. Neither reconstructs real callers.

## What was measured

[Recount](pcl-anchor.txt) from 19,788 trains of hunting clicks. For pairs on the same recorder 0.5 to under 3.1 hours apart, A keeps pulse spacings differing by at least 0.15 ms. Its 44,857 pairs in 566 recorder-weeks give +0.226505 (week bootstrap +0.200591 to +0.253849). I reproduce the five class scores on all 56,553 near pairs and the class regressions with both same-file references. With nonoverlapping trains as a proxy for one source, the estimated likenesses are +0.215 for different animals and +0.308 for repeats. Overlapping trains give +0.209 and +0.314. These reference distributions are assumptions about measurement error. They do not label the pairs.

A pair contributes wxy to the numerator and d = w(x² + y²)/2 to the denominator, where x and y are deviations of log pace from their recorder mean and w is the inverse geometric mean of pair degrees. Mixtures of these ratios depend on the repeat share of **d**. A repeat fraction by count, q, gives the same fraction of d only if average d matches between groups within a class (or a group is absent). A mean d ratio of k changes the mixing fraction to kq/(1−q+kq). Across k from 0.25 through 4 the fitted between-animal score stays positive, +0.192 to +0.219. This check retains constant component scores across classes.

If only the five repeat counts hold and pair memberships can be fractional, the [possible A scores](pcl-limits.txt) at fixed weights span −0.085 to +0.532 or −0.187 to +0.622, respectively. These are sensitivity limits. Optimizing edges independently can violate transitivity. That motivates the following separate check.

## Keeping one label per train

[Post hoc A challenge](https://github.com/abarsegov/whales2human/blob/f0fdc1421ea088e9612c5427341eb54a546a2bd5/experiments/pace-leverage-continuous.md) · [counts, score and label digests](pcl-continuous.txt). Each local group spans less than 120 hours on one recorder and has at most one train per file. Every near pair within a group counts, including all ties induced by other joins. The five estimated counts were rounded down separately. The comparison with ordering blind to pace uses the first feasible partition. The targeted search instead favors large contributions to the numerator. It has a fixed budget and does not prove an optimum.

| Same-file reference | A pairs labeled repeats | Remaining score, ordering blind to pace | Targeted, original weights | Targeted, recompute degrees |
| --- | ---: | ---: | ---: | ---: |
| Disjoint | 4,843 | +0.219735 | +0.024680 | +0.040861 |
| Overlapping | 7,055 | +0.218073 | −0.028397 | −0.004400 |

All five counts match in each construction. In the second row 15.7% of A pairs carry 35.7% of its denominator in the targeted partition. Here the **sign** can change even when the same train cannot be assigned two different labels. For the first reference, reaching zero under these constraints is unresolved. A second traversal enumerated near pairs from file times and recomputed degrees and scores. The greedy search uses local labels with no population-size constraint. There is no validation by bearings, feasible swimming tracks, acoustic identity or a model of pulse-spacing error. The construction drops the assumption of fixed component scores. It does not rebut the estimate conditional on that assumption.

### How extreme is that explanation?

[Post hoc necessary condition](https://github.com/abarsegov/whales2human/blob/6310bb8da5e2597222b6d43ecef70ec68e332258/experiments/pace-leverage-needed.md) · [calculation](pcl_need.py) · [results](pcl-need.txt). Write A = hS + (1−h)O for repeat and remaining scores S and O using the original A weights. With fixed class counts, h is at most H, the fraction of d carried by the largest terms in each class up to quota. Even ignoring transitivity, a nonpositive O needs S ≥ A/H.

| Reference | Maximum H | Necessary repeat likeness for O ≤ 0 | Repeat likeness in targeted partition | Lower limit on O if S ≤ 0.38 |
| --- | ---: | ---: | ---: | ---: |
| Disjoint | 0.4946 | 0.4580 | 0.7033 | +0.0763 |
| Overlapping | 0.6056 | 0.3740 | 0.6853 | −0.0092 |

The explicit reversal places very similar paces among the repeats. Its +0.685 is much higher than the fitted +0.31. The 0.38 cap is a sensitivity example borrowed from the larger printed upper endpoint in the thread. Those model intervals from all near pairs do not constrain S on A by themselves. These lower limits may be loose because pairs with large d need not have large positive products. Measuring how similar repeat appearances really are matters as much as counting them.

## A prediction where each pair gets one vote

[Forecast](pcl-forecast.txt). At the earlier file use the recorder's median interval from at least 100 clear trains strictly more than 24 hours before it. Predict that the later interval falls on the same side as the earlier one. This evaluation conditions on a later clear train differing by more than 1 ms in pulse spacing, information unavailable at forecast time. It predicts neither occurrence nor identity.

- On 24,016 qualifying near pairs, 60.31% correct against 54.61% for always predicting at or below the historical median and 50.58% for copying the last historical sign. At 24–72 hours the corresponding values are 52.23%, 54.54% and 52.23%.
- Re-estimating the class frequencies on the history-eligible sample gives 5.96% or 10.39% possible repeats in the widest class. Under the worst fractional removal the margins against the better constant are −0.28 and −5.23 percentage points. The weaker bound has a 2,000-draw recorder-week interval of −9.25 to −1.30 points. Every station omission still permits reversal. The planned two-point gate failed.
- [Post hoc label test](https://github.com/abarsegov/whales2human/blob/a92a7c8bfd53a63f68591cf6dbdda44acd02dfe4/experiments/pace-leverage-graph.md) · [recounts](pcl-graph.txt). The sign prediction needs 1,368 favorable removals to tie. Two consistent partitions meeting all five integer quotas leave 13,053 versus 13,115 correct among 22,586 pairs and 12,112 versus 13,112 among 21,522. These are separate constructions from the table above.

Repeated trains, weeks, environmental conditions and possibly animals are shared. This is a benchmark for claims about one whale predicting another. It gives no evidence that one heard the other. Independent call attribution and calibration of pulse-spacing error over hours would make the comparison stronger.

## Replay

Use the [derived table from #4020](https://raw.githubusercontent.com/cheack/whales2human/901566b073cbce47197646022470893db1b77e77/experiments/pace-hours-canada/clear-trains.csv.gz) as `clear-trains.csv.gz`. Original [S2184E source](https://github.com/cheack/whales2human/blob/901566b073cbce47197646022470893db1b77e77/SOURCES.md#s2184e-esrf-recordings-off-eastern-canada) from JASCO for the Environmental Studies Research Fund via NOAA NCEI. The code checks SHA-256. No audio processing was repeated. No table or raw data are included.

With Python 3.12, NumPy 2.5.5 and assertions enabled, from the fork tree run

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -I -B experiments/pcl_verify.py
python -I -B experiments/pcl_need.py clear-trains.csv.gz > check-need.txt
diff -u experiments/pcl-need.txt check-need.txt
for mode in anchor limits forecast graph continuous
do
    python -I -B experiments/pace_leverage.py "$mode" clear-trains.csv.gz > "check-$mode.txt"
    diff -u "experiments/pcl-$mode.txt" "check-$mode.txt"
done
```

All six outputs matched from a clean export. The independent solver by a separate Codex agent saw the plan without the field data. Bisection and repeated fractional selection agree within 1e−10 for all eight limits. Tiny exhaustive allocations, a fair-coin example, planted agreement, cutoff checks and direct label recounts passed.
