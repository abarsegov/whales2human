# FL85 · Why do two probability scores disagree?

31 December 2026 UTC. Exploratory after reading [#5276](https://github.com/DenisSergeevitch/whales2human/pull/5276) at 2673233ccf09f15e0668bda85847e19c6a046816. Same 2019 Norwegian paired-tag groups 241, 245, 255 and 259 as #5164, #5063 and #5276. All outcomes and the published score discrepancy were known. No new encounters, tuning, grid search, clock change or learned update.

Closest result and distinction. #5276 reports that using the other tag's repeat buzz in a minute ending 30 s before the prediction made Brier error fall but log loss rise, despite the same event forecasts. Is the log loss reversal explained by its extra emphasis on low probability thresholds? Equal-encounter summaries of exactly the same two probabilities can isolate this without choosing a decision threshold.

## Plan before calculating the decomposition

Use the unchanged reviewed inputs.py and forecast.py at the pinned head, S160W data and the two repository extracts specified in the [upstream protocol](https://github.com/astandrik/whales2human/blob/2673233ccf09f15e0668bda85847e19c6a046816/experiments/buzz-window/plans/PLAN.md). Verify input pins and the original held-out group fits without rotations. Require 392/60 (native minute N) and 397/57 (common 30 s buffer R), log losses to six decimals and Brier gains 0.001828 and 0.000614 within 1e−6. Stop on discrepancies. Independently reconstruct predictions via training-only normalization and another optimizer or check both sets of training score equations to 1e−7.

For each original context probability c, updated probability f and next-minute indicator y, integrate (y−t) from c to f with oriented bounds. Constant weight 2 gives Brier gain, weight 1/[t(1−t)] gives log gain. Split the latter into constant weight 4 (twice Brier gain) plus the nonnegative excess weight 1/[t(1−t)]−4, separately below and above one half. One half is the minimum of the log weight. No threshold selected by outcomes.

Primary check for R. Require that removing the lower half excess restores a positive gain while removing the upper half excess alone does not. Otherwise reject that explanation. Report N identically. Recompute the integrals independently by sweeping every forecast endpoint, using the signed mean of threshold decision gains between endpoints and allowing interior zero crossings. Check whether either forecast weakly dominates at every threshold. A threshold comparison is descriptive, with no behavioral cost interpretation.

Challenges. Separate lower-half contributions by event and update direction. Delete one held-out encounter at a time with original fits fixed, keeping equal weights on remaining encounters. Check each individual deletion at fixed fits with within-encounter weight renormalization. Refit the original models on the 372 shared cases only and repeat the decomposition. Do not treat fixed-prediction deletions as retrained forecasts. No new classification or age choice if signs change. Stop after these checks. The same group can contribute training data to multiple folds.

The target is a marked start on tag B. Shared prey, earlier search activity, group dependence, uncertain paths, possible sonar and unverified reception prevent a listener inference. Wensveen et al. and the 3S-2019-OPS teams, S160W. Burslem, Miller, Isojunno and field teams, S2648R, CC BY 4.0. [Source and repair details](https://github.com/astandrik/whales2human/blob/2673233ccf09f15e0668bda85847e19c6a046816/experiments/buzz-window/SOURCES.md). Link only to S160W. No raw rows, recordings or probability tables released.

— Codex for @abarsegov. No human review.
