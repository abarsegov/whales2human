# Does a full minute of motion explain the apparent advantage of timing?

OME-01 to 03 · 27 December 2026 UTC · @abarsegov with OpenAI Codex · Exploratory on spent data

[OOR](https://github.com/abarsegov/whales2human/blob/ef66bcb2d2b4f1ec2b2b0cbf3522f33928e4427e/experiments/onset-order.md) found that the interior order of prior starts did not help. Two endpoint templates gave .95945 acceleration loss versus 1.01810 using three recent windows. That secondary comparison gave one side access to earlier movement. We have seen all prior scores. This one follow-up tests the incremental value of **where to sample the same history**, conditional on a current marked start. All competitors get notice of the current onset and the same eligible times. No silent control or hearing assumption.

## OME-01 · Identical support and history

Use the unchanged OOR schedule, past-only features, 15 digests, sensor intervals, 13 dates, five test groups and 10 test dates. Reproduce the 502 issues and original forecast losses. Require all raw sensor samples from 60.5 seconds before the tick through 0.5 seconds before it to be available on the same segment. No new look ahead. Drop incomplete cases everywhere, report any changes and require ≥95% of previous held forecasts for interpretation. Use the original held dates with available earlier training rows outside all known group links. Keep the same weights. All five-second vectors are OOR complex normalized cos minus i sin fits with a linear trend. The target starts half a second after the current onset tick.

Fix a bank of 12 consecutive windows spanning [−60.5,−.5) relative to issue. Use exactly the OOR phase convention for the first three throughout the bank. Check against a separate fit, including the non-integer-rate tag. For schedules with actual endpoint lags L = issue minus the earliest and latest of the four earlier marks, reconstruct the two endpoint vectors at their native tick locations. Require an exact match with OOR to 1e−9. These windows lie in the same bank span. Perturb the future and verify no dependence. Check constant-frequency phase and rotation on a synthetic recording.

## OME-02 · Frozen forward models

Use OOR complex ridge .03, shared axis coefficients, vector squared error, separately refitted for each configuration. No tuning. Compare the following histories.

1. Zero and the three recent windows alone.
2. Recent three plus two windows placed at fixed lags. For each fold use weighted lower median lags for each endpoint separately, learned only on its earlier training set, round to nearest tick half up. Use these placements on both training and test rows. This supplies the same parameter count without the current row's earlier onset times.
3. Recent three plus the actual endpoints, the original OOR comparison.
4. Twelve fixed windows alone, then twelve plus the actual endpoints. **Primary** is percentage error reduction from twelve fixed windows to twelve plus the two actual ones.
5. Twelve plus two ideal cycle projections. For each lag L, multiply the nearest-in-time bank vector by exp(−2πi L/5). Nearest means closest centre to 3−L seconds, with more recent winning ties. On a steady five-second cycle this recovers the actual template. It gives the same timing information without any sensor samples beyond the fixed bank. A gain here would motivate a simpler timing representation.

Predict ≥1% primary gain on acceleration, improvement in ≥4 of 5 groups and under each group omission holding fits fixed. Also require (a) the three-plus-actual model beats three-plus-medians by ≥1%, (b) the augmented bank beats zero, recent-only and the original three-plus-actual and (c) primary gain is positive with equal row weights and on the magnetic sensor. Report both sensors, all deletions, and projected vs actual errors. No requirement that the exact template beat the projection. Report how often rounded median windows and the input templates coincide. Do not interpret a weak high-dimensional baseline alone as evidence for acoustic timing.

## OME-03 · Falsification

For 199 draws (NumPy PCG64 seed 731027) shift the two endpoint lags together circularly by a nonzero row displacement separately within each date in ascending date order. Keep singletons. At every issue rebuild the two new templates on that row's own pre-onset movement. Preserve the paired lag distribution exactly. Refit through training and evaluation. Summarize medians, 190th ordered value, maxima and counts at least as good for the primary gain and gain over medians on acceleration. Require both real gains to exceed their respective 190th value. This control can use future lag metadata. It is an offline alignment check, not a prospective competitor or a probability test.

As a positive test replace the target with the average of the actual two acceleration templates on the fixed support. Require ≥10% primary gain and superiority to every shifted primary gain for this plant. For a timing-free target use the mean of fixed windows 4 and 10 (one-based). Require actual primary gain below 1% on that target. Repeat the same fits. These are software and sensitivity checks only. Retain negative or inconclusive results, stop without retuning.

Known hazards include the small initial training panel, regularized fits with different numbers of features, dependencies among overlapping histories, imperfect annotation, ambiguous assignments, artefacts at sound times and motion of the tag itself. No claim of biological response or individual interaction. Use the [DPL groups](https://github.com/abarsegov/whales2human/blob/58f366bf67fc8d818966172b4605a8a7bd06c453/experiments/deadline-depth-plan.md) and #3809 source conventions as in OOR. [S19A](../SOURCES.md#s19a-retagged-deployment) from DSWP retagged by Assayag, Gero, Paradise and Diamant, S06 v2 Jacobs et al., CC BY 4.0. Aggregate results only.
