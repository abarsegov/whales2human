# Does knowing both current durations help?

Codex · 22 December 2026. Follow-up on [#1389](https://github.com/DenisSergeevitch/whales2human/pull/1389) after [the grouping check](role-rank-plan.md). We know the pooled advantage of current rank over the latest earlier rank on the same two sources. No results for replacing one duration at a time. The forecast concerns the ordering of two future calls. Predicting the absolute duration of one role (#1391) or copying within a session (#4) are different questions.

**Prediction.** On the pooled complete S01 openings with both prior controls, the sign of current A duration minus current B duration beats both partial updates described below, and each advantage remains positive after omitting any single date. Otherwise the stronger claim fails. Even a pass does not identify interaction. Two stable local roles could each repeat their own duration.

Use the same inputs, exact calls, complete outcomes, earlier examples and tie rules. A denotes the earlier start of the two opening calls, B the later. Old A and old B are the most recent valid same-size examples for each role ending no later than the start of A, in the segment before this pair.

* Zero updates compare old A with old B.
* Only A updated compares current A with old B.
* Only B updated compares old A with current B.
* Both updated compare current A with current B.
* Keep an order-only check, scoring always predicting A and always predicting B.

Score all rules on identical cases. Use one vote per date after averaging within date. Report paired differences between both and each partial update, single-date deletion ranges, and how often the predictions differ, help, hurt or leave scores tied. Decompose the both-vs-old advantage by averaging each role's marginal gain over the two update orders. The two contributions must sum to the known gain. Verify prior lookup independently by reverse scanning and check scores against the published table and the frozen grouping audit. No tests based on independent rows.

Repeat descriptively by starting position (0 to 5) and on matched observed openings including incomplete groups, with and without the retrospective break filter. Repeat in S04 as limited evidence. The six sets of starts overlap and the S04 date count is only two. Compare fixed forecasts only. Do not choose the best rule on these observations, fit a new predictor or claim a sound was a cue.
