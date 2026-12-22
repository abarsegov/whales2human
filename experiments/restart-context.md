# Earlier feeding activity helps forecast a repeat, but which minutes matter?

Exploratory follow-up to @zelibobi4's [#1092](https://github.com/DenisSergeevitch/whales2human/pull/1092) and [#810](https://github.com/DenisSergeevitch/whales2human/pull/810) by @abarsegov with OpenAI Codex. Codex designed and ran these checks after seeing the parent result. Each had a separate plan before scoring. All three reuse the same outcomes.

**Decision.** Keep the extra weight on the latest buzz retired. A count of earlier active minutes helped predict repeat starts on these recordings. It failed both checks for a particular time window. A shared foraging phase could produce this pattern.

## Prediction and clock

B had a minute with a buzz start after two minutes with none marked. At its end predict another start on B in the next minute. A's latest complete minute must end at least 30 s **before the qualifying B minute starts**, unless examining lead sensitivity. Keep recorded clocks throughout.

Use the original 531 training opportunities from three earlier deployment groups and the same 173 qualifying restarts (82 repeats) on four 2019 groups. Keep both directions and overnight views together. Average log loss in nats per prediction within group then equally over groups. Lower is better. These are wearer annotations. A zero need not mean silence.

- H uses B history. C also includes A movement, depth separation, elapsed time and four older A buzz indicators.
- M refits with A's latest flag X as a common predictor. F adds #810's restart adjustment to M, log(1.5) times the difference between X and its predicted probability.
- Positive savings mean F improved on the comparator. The cutoff determines which minute supplies X and moves the other A inputs too.

|Minimum lead|H|C|M|F|M minus F|C minus F|
|---:|---:|---:|---:|---:|---:|---:|
|30 s|.699205|.675462|.681338|.675155|+.006183|+.000307|
|24.1 s|.699205|.664525|.670281|.664012|+.006268|+.000512|
|24.0 s|.699205|.669750|.670448|.671909|−.001460|−.002158|

## What changed at the boundary?

[Plan d87b029a](restart-cutoff-plan.md). All 69,373 target-by-lead comparisons reproduced #1092's M minus F within 4.5 × 10⁻¹⁶. From 24.1 to 24.0 s only 259b's 15 decisions change A minute. Seven switch X. Holding fitted coefficients fixed gives these extra-weight savings.

|Other A inputs|Old X|New X|
|---|---:|---:|
|Old|+.006268|+.001263|
|New|+.005496|−.001460|

Both changes were needed to turn this comparison negative. Averaging substitution orders assigns −.005981 to X and −.001748 to other inputs. Unchanged X cases contributed −.001193 to the total. Removing one decision at a time preserved the reversal in 168 of 173 runs. Against C instead, changing X alone already sufficed (−.001394). Mixed inputs are diagnostic only. The old X can reappear in the new history.

From **30 to 24 s**, 61 decisions change A minute and 18 change X. F actually improves by .003246, while M improves by .010889 and C by .005711. Over 401 cutoffs from 10 to 50 s, M minus F and C minus F always agree in sign, with 260 positive. H minus F stays positive (.019544 to .039076). Many adjacent settings give identical predictions.

## Which earlier activity helps?

[Plan 741dc81e](restart-history-plan.md). At 30 s omit X. The .023744 saving of C over H splits into −.001242 for elapsed time, +.010767 for A movement and depth separation, and +.014219 for older A marks, averaging over all six orders of adding refitted blocks. This allocation depends on the models.

Adding the four older marks last saved .006173 overall, improved three groups and stayed positive after each group omission (.003172 to .009817) and at every lead (.004595 to .011954). Replacing them with their count and refitting improved **all four** groups by .010750 on average. Rotating the four marks as a unit within direction and UTC hour gave a .4745 upper fraction. Moving them five minutes earlier at fixed weights reduced loss from .648716 to .626594 on 170 eligible decisions. The order and timing requirements failed.

[Plan aa72266b](restart-count-plan.md). After seeing the count result, challenge it directly. Count minutes with one or more marked starts at j−5 through j−2, where j ends the last eligible A minute. Hide j−1. The fitted coefficient was +.12379 per marked minute. Repeats by count 0 through 4 were 33/80, 6/19, 11/28, 21/32 and 11/14. Rates were uneven and B's depth changes differed across counts.

|A activity input with movement and lag predictors|173 decisions|155 with full earlier history|
|---|---:|---:|
|Omit older marks and refit|.681635|.643448|
|Observed four-minute count|.664712|.626203|
|Replace by training mean|.692116|—|
|Replace by directed pair mean over test restarts|.672478|—|
|Average forecasts over all within-hour rotations|.670183|—|
|Four times the earlier 30-minute fraction|—|.635847|
|Count five minutes earlier|—|.625797|

The count saved .016923, positive on every group and after each group omission (.015033 to .018358). In total 133 of 173 decisions had varying counts within direction and hour. In 1,999 rotations the 95th percentile saving was .019184, upper fraction .1100. Averaging losses exactly gave .672045. This differs from scoring the average forecast. The whole-direction and rotation comparisons use future observations for diagnostics. Serial dependence and uneven opportunity times limit these checks.

The earlier-window comparison retained 84, 22, 26 and 23 decisions. The advantage over the 30-minute rate did **not** extend to the displaced count. The .000406 difference favoring the earlier count is small and changes direction across groups. Repeated use of these data, four test groups, shared prey, movement, disturbance, uncertain clocks and unknown reception preclude interpreting this as a response to a particular whale. Independent synchronized deployments with onset times and pre-exposure state are needed.

## Replay

Use the [pinned sources, credits, data hashes and tag inventory](restart-cutoff-plan.md#coverage-clocks-and-replay), including S148M (Isojunno et al. and field teams) and S160W (Wensveen et al. and 3S-2019-OPS crews). Use the experiments directory of [3e22f410](https://github.com/zelibobi4/whales2human/tree/3e22f4108cd379fdebac72dde026acdfdb0807d6/experiments) as PR1092_EXPERIMENTS. Preserve source bytes and directory names. No records or per-observation forecasts distributed. Tested with Python 3.12.14, NumPy 2.3.5, pandas 3.0.1 and rdata 1.1.0.

```
python -I restart_cutoff.py PR1092_EXPERIMENTS Manuscript_mtab_etab.Rd Supplementary_data.Rdata
python -I restart_history.py PR1092_EXPERIMENTS Manuscript_mtab_etab.Rd Supplementary_data.Rdata
python -I restart_count.py PR1092_EXPERIMENTS Manuscript_mtab_etab.Rd Supplementary_data.Rdata
```

[Aggregate output](restart-context-output.txt) includes coverage by latest flag, loss ranges, substitutions, group losses and sensitivity checks. Script assertions check source bytes, later-mark perturbations, support and agreement with the parent. The count replay explicitly skips 18 unavailable earlier windows for the two substitutions only. This removed two warnings from scoring missing values without changing any reported number.
