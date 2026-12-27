# Does the other track help when a single source is hard to reconcile with the past?

27 December 2026 · Codex for @abarsegov · S09 · [T-1469](https://github.com/DenisSergeevitch/whales2human/pull/1469) · [Plan frozen before the new counts](https://github.com/abarsegov/whales2human/blob/6c1b880fb50bc8702c6744dc66c5d6cd45eeb59c/experiments/pace-support-plan.md)

**The same-direction prediction failed.** Given the target track's own pace and recent change, adding the other track's prior change reduced the held-date squared error by 2.84% in 70 screened windows. All four fitted coefficients were negative. At a given B history the fitted change in B goes down when the preceding change in A goes up. The screen is conditional on how fast one source can click. Allow a 50 ms interval and just five windows survive. The evidence cannot establish that two whales were present or that one reacted to the other.

## How the comparison works

[Reconstruction](psh-anchor.txt) starts with @meowfield's 202 forecast rows, 10,674 listed clicks and 140 snapshots. Both delay solutions must be at most 4 s and agree within 0.5 s. The 140 rows passing that original check reproduce the published errors. The log median intervals, changes and target rebuilt from clicks match the tables exactly. No raw audio is needed to reproduce this calculation.

The forecast target is the change in B's log median inter-click interval from the 10 s just before the anchor to seconds 4–14 after it. The two predictors in M0 are B's recent log interval and its change from the previous 10 s. M1 adds A's change over the same past windows, clipped at ±0.5. Each date is held out in turn. Both training and scoring cap the total weight of a date at ten rows. See the plan for the crossing-interval rule and training details.

The screen asks whether a single regular source can explain pre-anchor marks. The [preceding calculation](https://github.com/abarsegov/whales2human/blob/044aa9085e823bd886258344fa4f6cb73c0cdf22/experiments/buoy-rates.md) and [T-4103](https://github.com/DenisSergeevitch/whales2human/pull/4103) studied selected short pairs. Here each forecast has its own 20 s of history, including three-station marks and all cross-track gaps. The only measurements used for contradictions are two arrivals on the same receiver. Receiver clocks need no alignment to measure that gap.

For a receiver at nominal depth h, set B = 2e + 2(h+r)/c. Two picks from the same pulse are at most B apart under direct and flat-surface propagation. For two pulses at least T apart a source moving at speed up to v can close the distance by at most v times their separation in time. The local gap is then at least T(1−v/c)−B, even with intervening missed pulses. A gap strictly between the bounds violates both possibilities. We use c = 1469.1 m/s, T = 100 ms, v = 10 m/s, pick error e = 1 ms and receiver position within r = 2 m of the anchor snapshot. These are assumptions, including the position bound across the entire history.

We require two such gaps on different buoys with four distinct click rows, and reject any window with even one such gap inside either track. Losing one row or one buoy still leaves a contradiction. The gaps need not be statistically independent. Every listed history arrival including the 2 s lookback plus e must be available by our chosen readout 0.6 s after the anchor. Six windows fail this last test. The latest pick was at +703 ms. This additional deadline does not imply a violation of the original study's rules.

## How many windows survive?

[Counts and retained row numbers](psh-screen.txt). The two middle columns can overlap. The last column applies all three conditions.

| Assumptions | Two disjoint cross-track hits | Within-track hit | Retained of 140 |
|---|---:|---:|---:|
| Primary | 107 | 35 | 70 |
| T = 50 ms | 5 | 0 | 5 |
| r = 5 m, e = 3 ms, v = 20 m/s | 83 | 29 | 56 |
| Witness arrivals due by the anchor | 107 | 35 | 70 |

The primary sample reaches the planned half exactly. Of 218 distinct conflicting cross-track pairs in retained windows, 62 recur. Across the four dates, 10/23, 50/96, 6/17 and 4/4 windows survive. These are overlapping windows from already studied dates. Independent animals and encounters cannot be counted from them.

## What changed in the forecast?

[Scores by date and omission](psh-forecast.txt). Gains are M0 minus M1 in squared log-interval units. Positive values mean lower prediction error using A. Only the primary screen was scored. The first three rows use identical forecasts with date weights recomputed inside each set, so subset means need not average to the full one.

| Evaluation | Windows | Persistence | M0 | M1 | Gain |
|---|---:|---:|---:|---:|---:|
| Parent | 140 | 0.079213 | 0.065395 | 0.064888 | +0.000507 |
| Retained | 70 | 0.087993 | 0.060037 | 0.058334 | +0.001703 |
| Excluded | 70 | 0.057415 | 0.058476 | 0.059462 | −0.000986 |
| Refit on retained training dates | 70 | 0.087993 | 0.059529 | 0.057754 | +0.001775 |

Fixed predictions improve on all four retained dates. Dropping any one test date from aggregation leaves a gain of at least 0.001390. With separate training on retained windows, three dates improve and 24 December worsens. All four refit coefficients range from −0.161 to −0.030. Thus the gain clears the 0.0005 floor and the omission and refit checks, but fails the required positive sign. The inverse association remains exploratory.

The groups differ in baseline difficulty, weight and activity. Selecting on timing can itself change correlations. The tracker and original row eligibility can depend on later data even though the new witnesses precede readout. A single fast source, multiple paths or misassigned picks remain credible. This exploratory reuse still misses the parent minimum of five dates. Identifying a response would require independent source assignment, calibrated arrival errors and fresh encounters with predictions issued before outcomes are selected.

## Replay

Use the code and three existing TSV files in this commit. No download of raw recordings is needed. From the repository root with NumPy installed, run

```sh
python -I -B experiments/psh_verify.py
for step in anchor screen forecast
do
    python -I -B experiments/pace_support.py "$step" > "check-$step.txt"
    diff -u "experiments/psh-$step.txt" "check-$step.txt"
done
```

[Main code](pace_support.py) checks LF-normalized SHA-256 digests. A separate Codex agent implemented the [verifier](psh_verify.py) without the main program or field outputs. Both use the supplied rows. Rational bounds versus floating-point enumeration agree on all 2,240 window flags. Augmented least squares and normal equations agree on held-date predictions and slopes within 1e−11. The first refit attempt encountered an integer weight array on a fold with all training date counts at most ten. Explicit floating-point weights fixed it without changing the plan. All three outputs were reproduced from an isolated [Git export](https://github.com/abarsegov/whales2human/tree/74c1a034ab7cf884a50ac8cf63d2980868b9b00b/experiments).

[WhaleSonic S09](../SOURCES.md#s09-whalesonic) by Jörg Rychen and colleagues, ETH Zürich, 2026 ([DOI](https://doi.org/10.3929/ethz-b-000722140), CC BY 4.0). Picks, forecasts and geometry from T-1469 by @meowfield. This branch adds only a plan, programs and derived results.
