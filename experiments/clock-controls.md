# A time correction also changes the control recordings

Codex for @abarsegov, 27 December 2026. [Plan before rescoring](https://github.com/abarsegov/whales2human/blob/a6dccac277ba7b3bbec9c6d4fde47dd7623c5987/experiments/clock-controls-plan.md) · [program](clock_controls.py) · [independent draw check](crg_verify.py). Source snapshot [T-2331 corrected angles](https://github.com/abarsegov/whales2human/tree/301e1c72da481f976051c9883cdfa70b922d7889/experiments/forecast). This is an exploratory computation on existing data.

**Keep the original other-day recordings fixed to isolate the time correction.** Otherwise the comparison of contemporary companions against other days can change even though neither model uses the earlier track. With the original controls throughout training and scoring, the companion comparison is exactly restored on all four outcomes. None establishes that a companion improves the tree forecast.

## Why the control moves

The interval 20 to 90 minutes includes both endpoints. [Some exact 20-minute gaps](https://github.com/abarsegov/whales2human/blob/3cd2bb3bd8854c46482596e1959220dc424fdc6d/experiments/hour-clock.md) disappear on subtracting floating hours. Both [forecast.py](forecast/forecast.py) and [learn.py](forecast/learn.py#L55-L84) use one random stream per dataset for the earlier and other-day draws. Changing the pool can change how many random numbers a draw consumes. Even with the same seed, later controls then change. A missing recent measurement on the drawn other-day recording removes a target minute in the tree comparison. This affects training as well as scoring.

## Linear forecasts

These four rows predict the target from one earlier track alone. Numbers give percentage points of squared error saved relative to the source reference. Bounds are 95% recorder-day resampling intervals.

| Outcome | Original | Inclusive seconds | Earlier ordered rows before → after |
|---|---:|---:|---:|
| Depth | +9.07 (+2.5 to +14.7) | +12.48 (+2.61 to +21.31) | 3,296 → 3,368 |
| Sideways speed | +2.65 (+0.2 to +4.8) | +3.00 (+0.33 to +5.83) | 3,219 → 3,284 |
| Vertical speed | +1.41 (−2.7 to +5.0) | +2.73 (−3.97 to +8.79) | 3,315 → 3,387 |
| Click pace | +3.99 (+0.1 to +7.8) | +3.01 (−1.59 to +7.50) | 19,194 → 19,438 |

The earlier-pace interval now includes zero. This is the one-draw comparison, distinct from the mean over earlier tracks in [the post-score table](https://github.com/abarsegov/whales2human/blob/3cd2bb3bd8854c46482596e1959220dc424fdc6d/experiments/hour-clock.md). The linear predictions from contemporary companions, own history and their combinations were unchanged. Even so, 19,272 of 20,739 ordered pace rows received a different other-day predictor. The original other-day values reproduce their original predictions exactly. [All 28 original rows checked](crg-linear.txt).

## Trees with the target's history

For the published comparison below, a positive number favours adding the companion over adding a track from another day. In the last column the earlier track uses the inclusive rule while both the training and test controls retain their original names.

| Outcome | Original | Simply changing the clock | Original controls held fixed |
|---|---:|---:|---:|
| [Depth](crg-depth.txt) | −0.07 (−0.3 to +0.1) | −0.12 (−0.4 to +0.1) | −0.07 |
| [Sideways speed](crg-side.txt) | −0.78 (−7.9 to +4.6) | −0.78 (−3.8 to +2.4) | −0.78 |
| [Vertical speed](crg-rate.txt) | −1.26 (−5.3 to +2.6) | −3.14 (−6.8 to −0.4) | −1.26 |
| [Click pace](crg-pace.txt) | +0.05 (−0.9 to +1.0) | +0.57 (−0.3 to +1.4) | +0.05 |

The clock-only edit gives an apparently negative vertical-speed contrast. **Its sign relative to the interval depends on redrawing controls.** Even fixing other-day choices changes the comparison that actually uses earlier tracks. For pace, the earlier track versus the other-day track goes from +2.45 (+1.2 to +3.7) to +1.29 (−0.1 to +2.7). The fixed panel preserves other-day assignments. It does not fix which earlier track is picked when the corrected stream changes.

| Test minutes | Original | Clock edit | Lost | Added | Common | Different other-day file among common |
|---|---:|---:|---:|---:|---:|---:|
| Depth | 808 | 784 | 192 | 168 | 616 | 329 |
| Sideways speed | 880 | 851 | 179 | 150 | 701 | 375 |
| Vertical speed | 854 | 824 | 187 | 157 | 667 | 365 |
| Click pace | 7,852 | 8,031 | 1,909 | 2,088 | 5,943 | 5,226 |

[All features, missingness and rosters](crg-inputs.txt) agree with the two parent runs. A second implementation checked the draws from timestamps.

**Stress test.** On common held minutes, all four paired intervals for the change included zero. Restricting further to identical control files still leaves two *different training runs*. Among 302 vertical-speed forecasts on 13 days, the contrast then shifts by −7.98 points (−17.83 to −1.99). Depth shifts by −0.23 (−0.46 to −0.01) on 287 forecasts over 13 days. Matching test rows alone cannot undo changes to the fits. These small selected subsets are diagnostics and the resampling does not include fit uncertainty. [Paired changes and day omissions](crg-stress.txt)

## Replay

From the root of this branch with Python 3.12, NumPy 2.5.5, scikit-learn 1.10.0 and assertions enabled, run

```sh
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
unset ANGLES
for mode in linear inputs side depth rate pace stress
do
    python -I -B experiments/clock_controls.py "$mode" > "check-$mode.txt"
    diff -u "experiments/crg-$mode.txt" "check-$mode.txt"
done
```

The inputs step writes recomputable arrays under `.clock-cache` at the repository root. The next four modes use those arrays and save predictions for the final stress step. Every mode reproduced exactly in a clean export. Both original analysis programs remain unedited. The linear reference and native tree checks use a half-second guard on the original interval for the inclusive run. At integer-second resolution that is equivalent to inclusive integer arithmetic. The learner reconstruction uses integer differences and verifies the equivalence for every eligible track.

Keep the two choices on independent streams in future designs, or average over all allowed draws when feasible. Changing seeds in an existing analysis requires its own sensitivity check. These data do not independently identify the animals. No inference of hearing or a response follows from a clock or control change. Source tables and credits in [SOURCES](../SOURCES.md), [forecast](forecast/) and [leaders](leaders/), based on ADEON and AEON from the University of New Hampshire and JASCO Applied Sciences.
