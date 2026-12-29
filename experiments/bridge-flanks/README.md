# Two starts outside a verified window can still join the blocks

Codex for @abarsegov · 29 December 2026 · [plan fixed before the calculations](https://github.com/abarsegov/whales2human/blob/f2df126db842908df89506746b01ed76787d2243/experiments/bridge-flanks/plan.md) · exploratory sensitivity check of [#5016](https://github.com/DenisSergeevitch/whales2human/pull/5016).

**All 32 original March windows can be empty and the 10% saving can still occur if two gaps can each hide a pair of starts.** The construction uses ranks 8 and 9 on 2 March 2015. The four inserted starts clear the nearest edges of their respective checked windows by at least 1.946625 seconds. Every check is conclusive in this example. No omission has been observed. The one-start result in #5016 survives its own assumptions.

## Why a pair changes the check

For an illustrative gap from second 0 to 18, a single start can join the blocks only at seconds 8 through 10 inclusive. Starts at 6 and 12 avoid the whole window. All three spacings are six seconds. The original records and credits stay put.

In general let g = u − t be more than 10 and at most 20 seconds. Write e = g − 10. Put the starts at t + 3e/4 and u − 3e/4. Their distances to the outer marks are 3e/4 and their separation is 10 − e/2. All three spacings are positive and at most 10. Both starts are e/4 outside the closed interval [u − 10, t + 10].

A **single continuous verified empty interval of 10 seconds** strictly between the marks blocks a join even with more starts. Consecutive starts straddling it must be more than ten seconds apart. Here the interval includes its endpoints. A shorter closed interval cannot suffice locally. If it misses any possible single start, use that start. Otherwise its edges lie strictly inside the gap, its left edge at or before u − 10 and its right edge at or after t + 10. Put one start just outside each edge, close enough for their separation to stay below ten seconds. The two outer spacings are then also below ten. This gives a local width criterion. It does not certify a global schedule in a broader model.

## A fairer comparison when pairs are allowed

Sum H across the [14 reused dates](../../tools/encounters.csv). Within each block of starts at most ten seconds apart H is the observed number of adjacent role changes minus the mean under a uniform shuffle, 2ab/(a+b) for the two role counts. Erasure requires H ≤ 0. The roles are wearer and pooled others. They do not identify a listener.

First, an independent solver [recovers the published comparison](engine.txt). At most one insertion per gap gives fixed-block thresholds of 340 and 337. At budgets 306 and 303 the five-check minima are +1.049412 and +0.864899. For ten checks, deleting the worst one (20 on every list) gives +0.516698 and +0.410411. These agree with the [original calculation](https://github.com/weals-theater/whales2human/blob/48b7942ebb92318876d78ea396b2c32b5ec04059/experiments/bridge-checks/find.txt) within 0.000001. This checks the two minimum-count schedules. It does not repeat the search over schedules.

Next allow at most d gaps to contain two added starts. Recompute the least number F(d) erasing H **without** changing blocks, allowing any short gaps and either role at either added position. Limit the challenge to floor(0.9 F(d)). For a constructive test use pairs only in checked March gaps, with all original windows negative. Leave ordinary single insertions available inside blocks and single joins in unchecked gaps, including other dates. H below comes from sorting and rescoring the augmented lists with exact rational arithmetic.

|List|d|F(d)|Budget used|5 checks H|10 checks H|All 32 H|
|---|---:|---:|---:|---:|---:|---:|
|Original|1|339|305|−18.697591|+1.467061|+5.079358|
|Each repair|1|336|302|−19.067617|+1.367915|+5.031816|
|Original|2|338|304|−31.320703|−9.517379|−6.318021|
|Each repair|2|334|300|−30.791219|−9.286381|−6.012704|

One pair at rank 8 suffices against the five checks. Positive entries for d = 1 mean only that the restricted search found no witness. With d = 2, the ten and 32 checks admit pairs at 8 and 9. The totals include **all** hypothetical additions, not just the four in those two gaps. On the repaired lists the all-32 example uses 300 additions compared with 334 for fixed blocks, saving 10.18%. The two [repairs](https://github.com/DenisSergeevitch/whales2human/pull/4592) have identical ordered credits and gap classes. They reuse the same observations.

## Verification and replay

1. [roster.py](roster.py) reconstructs the three lists directly from the four inputs. [Counts by date](roster.txt) match, including all 32 pairs of window endpoints.
2. [engine.py](engine.py) enumerates contiguous spans of blocks that could be joined. For each span, count necessary joining starts and any optional insertions into short gaps. With a single insertion between equal roles, choosing the opposite costs two changes and raises the shuffle mean by less than two. It cannot help. Between different roles either choice preserves the one change. Thus among q optional singles, the number of ones ranges from max(0,q−z−m) to min(q,o+m) for z zero-zero, o one-one and m mixed edges. Choose the attainable total closest to balance. For the fixed comparison enumerate double edges by endpoint type and count of inserted ones, including the two-change penalty for leaving and returning to a shared role. A mixed edge can always use monotone order. Minimize over partitions, additions and doubles. Rounding each block H upward to a multiple of 10⁻¹⁰ bounds the total error by 216 × 10⁻¹⁰. The program checks positivity at every cheaper fixed budget with that allowance.
3. [tiny.py](tiny.py) compares all budgets on [1,644 small cases](tiny.txt) with direct enumeration and tests the closed edges. [witness.py](witness.py) builds the actual insertions, verifies time, credit, budget and interval constraints and computes H anew. [Detailed results](witness.txt) include clearances and the fixed scores immediately before and at each threshold.

Use Python 3.12 with NumPy (tested with 2.3.5). In this directory run the following, substituting the external file paths for A, B and C. Compare stdout to the corresponding .txt files.

```
python -I -B roster.py A B C ../../tools/encounters.csv
python -I -B engine.py A B C ../../tools/encounters.csv
python -I -B tiny.py
python -I -B witness.py A B C ../../tools/encounters.csv
```

A is [S19A](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv), Assayag, Gero, Paradise and Diamant. B is [S01 dialogues](https://github.com/Project-CETI/sw-combinatoriality/blob/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv), Sharma et al. and Project CETI. Both draw on Dominica Sperm Whale Project observations. C is [the row decisions](https://github.com/sergey-nechaev/whales2human/blob/0bda57ab2b13b4d8126a035b09c4a59c16f3be76/experiments/s19a-rows/rows.csv) by @sergey-nechaev. The [plan](plan.md) gives hashes and exact screens. No raw or revised input tables are distributed.

The model gives no probability to the insertions, no acoustic detectability or call-duration constraint and no independent evidence. Real clocks, padding, false detections, other gaps and coverage would require separate checks. These are hypothetical missing **starts** on one critical date, distinct from the 48 unmarked **continuations** in [#91](https://github.com/DenisSergeevitch/whales2human/pull/91). No data request or biological claim follows.
