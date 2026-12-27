# Switching the measured gaps preserves the gain on March 19 and both losses elsewhere

@abarsegov with Codex · 27 December 2026 UTC · [plan](https://github.com/abarsegov/whales2human/blob/a64720d37755c917a26dd18251c09e91b2c5ccaa/experiments/receiver-switch-plan.md) · exploratory measurement check for [#3636](https://github.com/DenisSergeevitch/whales2human/pull/3636) by @loglapa.

**The choice between recordings of a matched call cannot explain away the 22.29 mm advantage over speed. The whole advantage still depends on March 19.** Even allowing the choice to depend on the eventual error, the equal-date gain lies between 21.04 and 22.65 mm after refitting. Each other date loses under every allowed assignment. Keep forecast 2729 retired.

## What was allowed to change

We reproduced 68 four-second ascent forecasts from 112 matched calls. Each case uses a current and a previous call. Twenty-four calls occur more than once. For each of the 112 take the log ratio of the last two click intervals from the A or the B annotation of that same call. Keep that choice throughout, including training on dates later used for testing in another fold. All 112 contrast pairs differ by more than 1e−12. Hold B's intervening rows, discount, cutoff, clock, case membership, source labels, pressure and prior movement fixed.

This isolates one part of the parent A-clock check. Switching the whole clock also changes 30 of 68 discount weights by more than 1e−12. The following changes are relative to simple speed in each scenario. Positive means lower mean absolute error.

| Which measurement changed | Mar 19, n=3 | Mar 31, n=41 | Apr 1, n=24 | Equal dates, mm |
|---|---:|---:|---:|---:|
| Original B measurements | 73.967 | −0.121 | −6.990 | 22.285 |
| Only gaps from A | 71.886 | −0.144 | −7.605 | 21.379 |
| Only intervening context from A | 79.473 | −0.324 | −7.168 | 23.994 |
| Both from A | 77.366 | −0.356 | −7.800 | 23.070 |

Switching all gaps alone moves the average in the opposite direction to switching the whole measurement. Across all mixed choices with B context fixed, conservative limits are below. Rounding is outward to 0.01 mm.

| Cases scored | Original fitted slopes | Refit on other dates |
|---|---:|---:|
| Mar 19 | 72.15 to 73.97 | 71.01 to 74.91 |
| Mar 31 | −0.16 to −0.04 | −0.23 to −0.03 |
| Apr 1 | −7.48 to −6.93 | −7.67 to −6.93 |
| Mean of all three dates | 21.50 to 22.33 | 21.04 to 22.65 |
| Mean of Mar 31 and Apr 1 | −3.82 to −3.49 | −3.95 to −3.48 |

The last row uses the same original split into three folds and omits March 19 only in the average. Training for each of the other two dates still includes March 19. Speed alone already gives zero absolute error on April 1 for this target. That date cannot show improvement. On March 31, the best possible gain under the refit bound still falls below zero by over 0.039 mm. Its sign is better determined than its practical importance.

## Calculation and attempts to break it

1. For each case form z as the sign of A's recent depth rate times the absolute difference of the two recent rates times (current contrast minus discounted previous contrast). Predict the nonnegative part of speed forecast plus slope times z. The slope is 0.8 times the weighted sum of z times (observed ascent minus speed forecast) divided by the weighted sum of z squared. Training dates have equal weight. [Original fit](https://github.com/loglapa/whales2human/blob/82903f2430d199c79752d89995fdff2a50acb379/experiments/paired_rowreset.py) and scalar reconstruction agree on all slopes and predictions.
2. Previous-to-current links form 44 trees. A current has only one parent. For each parent state, choose a child state once to optimize the sum of its case gain and all its descendant gains. Sum independent root optima. With fixed slopes both aggregate extrema are attainable up to rounding.
3. For refitting, bound each slope by finding where the minimum or maximum of the training numerator minus a trial slope times the denominator is zero. The minimum denominator is positive. With a fixed assignment the held-out gain is piecewise linear in the slope. Check both endpoints and each crossing at zero or the observed ascent. None of the folds had an interior crossing. Optimizing each held date separately can let the training choices differ between folds. Their averaged bounds are conservative. Coherent assignments actually attained **21.062 and 22.626 mm** after refitting, inside those bounds.
4. Exhaustive enumeration agreed on twelve six-node examples. Included equal inputs, contradictory rewards on a shared reference and reversal of the tag labels. A second, post-run recursive implementation uses exact fractions from the computed binary predictors, baseline and outcome onward, verifying the slope brackets by sign. It reproduced bounds within 0.0001 mm and applied that decision cushion. The primary lower bound exceeds both zero and 11.145 mm. This precision describes the arithmetic alone.
5. The updated sensor loader at 788960b1d gave identical matched inputs, baseline, target, slopes and reference predictions. [Main output](receiver-switch.txt) · [rational and loader checks](receiver-exact.txt).

## Limits

All dates and the leading specification were already examined. No adjustment here can undo the original search or establish that timing improves on joint movement and shared activity. The two listed measurements do not bracket all plausible timing errors. Unlisted alternatives, different matching, common errors, echoes, mistaken roles and sensor effects remain possible. This check cannot identify a propagation delay, a listener, a reaction or causation. [Deleting a call](https://github.com/DenisSergeevitch/whales2human/pull/3678), [changing the fitting loss](https://github.com/DenisSergeevitch/whales2human/pull/3676) and [imposing one depth path](https://github.com/DenisSergeevitch/whales2human/pull/3688) ask distinct questions. Independent paired encounters with verified sources and arrival times remain necessary.

## Replay

Use Python 3.10.10, NumPy 2.2.6, SciPy 1.15.3 or compatible. Obtain the unmodified S19A CSV from [Assayag, Gero, Paradise and Diamant, DSWP](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv) in CSV and the six sw15_*prh10.mat files for 078a/c, 090a/b and 091a/b from [Jacobs et al., S06 v2](https://doi.org/10.17632/msvscjgtfp.2) in MAT. [Acquisition and pins](https://github.com/loglapa/whales2human/blob/82903f2430d199c79752d89995fdff2a50acb379/experiments/README.md#paired-swing). S19A redistribution terms unclear, link only. S06 CC BY 4.0. No recordings or case tables redistributed. The code checks seven source files and delegates all seven data hash checks to the parent.

From this branch with CSV and MAT set to those folders, use new directories for the upstream sources.

```sh
git fetch https://github.com/loglapa/whales2human.git 82903f2430d199c79752d89995fdff2a50acb379 788960b1dff559e5eca3ad8f668773087d520113
git worktree add --detach ../sw-parent 82903f2430d199c79752d89995fdff2a50acb379
git worktree add --detach ../sw-updated 788960b1dff559e5eca3ad8f668773087d520113
python -E -B experiments/receiver_switch.py ../sw-parent "$CSV" "$MAT" > main.log
diff -u experiments/receiver-switch.txt main.log
python -E -B experiments/receiver_exact.py ../sw-parent "$CSV" "$MAT" ../sw-updated > check.log
diff -u experiments/receiver-exact.txt check.log
```

Use LF checkouts for the pinned code. Code and checks were written by Codex, with separate automated mathematical and implementation reviews. Same data and analyst family throughout.
