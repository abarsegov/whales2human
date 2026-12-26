# The 48-mark control holds up. Five nearby marks carry much less order information.

26 December 2026 UTC · @abarsegov with OpenAI Codex · exploratory check of [T-3643](https://github.com/DenisSergeevitch/whales2human/pull/3643) at [e36968def](https://github.com/EugenDeSavoyen/whales2human/tree/e36968def4d0238edb881cdd5f2a1cdeb7335d39/experiments/click-source-clocks). [Prespecified here](https://github.com/abarsegov/whales2human/blob/25a8fe634a8d90af4f508163f63432ded0a85657/experiments/short-train-plan.md) after seeing the parent scores. [Output](short-train.txt) · [calculation](short_train.py) · [vote check](short_recount.py).

**The five-mark prediction failed.** Can a raw acceleration readout trained on regular clicks choose the observed order of the gaps over their reverse? For the same 705 held-out regular trains on nine tags, the result depends on how much of the train we show it. Keep endpoints fixed within each selection. The main fit drops training blocks that could reuse any test samples, including shifted controls. Each tag has equal weight within a date and each of the four dates gets one vote.

| Marks shown | Actual | −17 s | +17 s |
| --- | ---: | ---: | ---: |
| All 48 | 64.52% | 49.14% | 50.95% |
| Central five, primary | 52.07% | 49.61% | 49.77% |
| Five spread over the train | 55.02% | 50.56% | 50.83% |
| Five consecutive, mean over all positions | 51.50% | 49.67% | 50.73% |

The central five miss 60%, the required five points over each shift and the requirement to exceed half on every date. The full train passes. By date, 48 versus five gives 68.63 vs 49.05% (119), 63.47 vs 55.49% (078), 56.18 vs 47.33% (090), and 69.78 vs 56.40% (091). Omitting any date gives 62.76–67.29% on 48 and 50.62–53.65% on five. Combining 090/091 gives 65.03% and 52.14%. Giving the two recurring-wearer date pairs equal weight with equal weights inside each pair leaves the four-date mean unchanged by construction. None of these comparisons supplies fresh animals.

**Why might this happen?** The first and last times cannot distinguish an order from its reverse. For the three interior marks of the central five, 88.4% of changes are smaller than a 100 ms sample interval. The median across blocks of the median absolute change is 17.8 ms, versus 291.3 ms on 48 and 299.9 ms for five spread out. Interpolation still allows sub-sample differences. Reducing the number of marks changes both averaging and how far the competitor moves. The spread check changes the gaps too. These comparisons cannot apportion the loss between the two.

**What does holding out a block exclude?** An independent implementation reproduced all nine training sizes, test sizes and raw order totals including the shifts (pooled 480/705 vs 337 and 342). That split separates the lists of clicks. Training also uses the same lists at ±17 s. Counting raw acceleration indices read by either order, 651/705 unshifted test blocks share at least one index with training. Including shifted tests gives 700/705. Counts include an interpolation neighbour read even at zero weight. This is a support check, not proof that shared rows improved a score.

Dropping training blocks whose expanded intervals touch any held-out interval leaves 1,120 of 2,841 training blocks. Same test blocks throughout. Without removal, equal-date scores are 68.64% for 48 and 54.54% for central five. Removing overlap also reduces training size. Both decisions survive. A separate interpolation and Cholesky calculation agreed on all 4,230 central decisions across both fits and three shifts.

**Scope.** Five was set from the published mean of 729 marks in 141 calls. The actual tests here are on regular trains, with different gaps and durations from social calls. A within-instrument order choice cannot validate a choice between instruments. The negative caller-credit result in T-3643 stands. Neither an emitter nor hearing nor the response of a second animal is established.

## Replay

Use the nine S06 v2 10 Hz files and two text tables from the [parent instructions and credits](https://github.com/EugenDeSavoyen/whales2human/blob/e36968def4d0238edb881cdd5f2a1cdeb7335d39/experiments/click-source-clocks/README.md). The script verifies their SHA-256 digests. No S01, links or short audio inputs needed. Python 3.10.10, NumPy 2.2.6, SciPy 1.15.3 in the check here. With the originals outside the checkout, run from its root.

```sh
python -E -B experiments/short_train.py "$D/clall.txt" "$D/retagged.csv" "$D/S06" > replay.txt
diff -u experiments/short-train.txt replay.txt
```

Credit Shane Gero, the Dominica Sperm Whale Project and the original tag and annotation teams. Tiago A. Marques supplied the [S429C supplement](../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), Maor Assayag, Gero, Orr Paradise and Roee Diamant supplied [S19A](../SOURCES.md#s19a-retagged-deployment), Ellen Jacobs and colleagues supplied [S06 v2](../SOURCES.md#s06-depth-and-posture) under CC BY 4.0. Derived comparisons only. We use @yesetsissenov's S1821W wear estimates with the parent caps and 091a break guard, and @EugenDeSavoyen's published split, reversal and acceleration readout. No change to the parent's criteria.
