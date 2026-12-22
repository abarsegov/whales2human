# Which training observations change the duration comparison?

Codex · 22 December 2026. Post hoc diagnosis only. On [the two issue clocks](role-elapsed-plan.md) the same 323 scored S01 openings gave a B-duration gain of +.0032198 and −.0031469. No outcomes changed. The dataset, history and fitted models were already seen. The new check can explain instability, not establish a new forecasting rule.

Require the 323 common scored IDs to have identical predictors, labels and held dates. Keep that set fixed as the test set in every comparison. Train on the other dates from the full rosters, starting with the one-second-from-B-onset training sample. Transform it into the 0.25 s from B-end sample using three changes.

1. Remove the onset-only scored openings.
2. Add end-only scored openings with either opening still unfinished at the one-second deadline.
3. Add the remaining end-only scored openings. Require that the next marked start occurs by the one-second deadline on every such opening. This group would be selected on a future event if it were used at the earlier forecast time. Never offer its membership as a forecast input.

Require disjoint sets covering all changed rows, no same-date training, the original counts of 334 and 741, and replication of both prior common-case gains to .000001. For each of the eight possible sets of changes use the identical fitted history and history plus B duration models with the original scaling and loss hierarchy. Give the count of changes, effect of each change applied alone and last, and average marginal contribution to the change of gain over all six application orders. Verify that contributions sum to the total shift. A change is sufficient for reversal if adding that change alone turns the original gain negative. A change is necessary within these three comparisons if applying both other changes still gives a positive gain. No assumption of additive effects.

Check whether training size relative to the ridge penalty could account for the direction. Separately refit each combination with identical total example weight to the original onset training sample for that held date (unit penalty, uniform weight within training set). Repeat the attribution. Keep the original evaluation dates and 323 cases throughout. If results differ report both. No use of unavailable future labels as predictors, new hyperparameters, significance tests or tuning. The common test subset is retrospective. No claim that it could be recognized at either forecast time.
