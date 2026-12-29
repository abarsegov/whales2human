# Why did the sign change at 18.8 seconds?

FL43 · 29 December 2026 · @abarsegov with Codex · explicitly post hoc. [FL42](README.md) found the sole sign change as the deadline passed 18.8 seconds, taking the recent sequential saving from −0.14894% to +0.10950%. We know the full sweep, that only A = 182b to B = 182a crosses this boundary, the older control, and the other comparisons in [delays.txt](delays.txt). All six dates are previously explored. No new tuning or claim of a biological threshold.

## Question

Is the increase mostly attainable by changing only the numerical age of the donor measurements in the design, while holding movement, labels and outcomes fixed? Age is constant within direction but enters both the pooled training set and each held-out forecast. The same issue can receive a substantially different prediction as this column changes.

Replay the [pinned FL42 method](plan.md) at g=18,800 and 18,801 ms only. Require 1,847 outcomes and 739 recent marks at each and the above savings to within 0.00001 percentage point. Validate the direction, changed lag and matched labels. Report exits and entries. Stop on mismatches. Use all groups at both deadlines and preserve the unaltered lag definition for the two real fits. The 1 ms change is a way to select the adjacent discrete regime. No claim about ms precision on the water.

## Decomposition before any hybrid scores

Use absolute error savings D = MSE(adapted) − MSE(recent) with equal group weights, in millionths of squared log units. Report the relative percentages too. Move from full left to left restricted to common rows, then to right restricted to common rows, and finally full right. Retrain all stages for every change. Attribute the middle step by averaging both orders of two feature switches. L changes only the lag field. M changes all other donor-dependent features, including depth separation and the buzz count outside the two windows. Average each switch's marginal change over the other switch being off and on. Report all four versions. The mixed versions are accounting devices and cannot be deployed as sensor readings.

Predict that the lag attribution accounts for **at least half of the full D increase**, and that lag alone on common rows changes recent savings from negative to positive. Require both. Otherwise discard this explanation. Report the two row changes separately. Partition each D contribution into date 182 and all five other groups, retaining the factor 1/6. Changes on other dates can arise through the training fit. Also give the analogous decomposition for the older cue, and show change in the adapted and augmented MSEs separately. Check whether the changed time feature lies outside training support on 182. Compare deleting the lag column entirely and using only B history on both common panels. The latter must agree to numerical precision. No additional feature search.

Cross-check all new designs using [the independent implementation](independent.py), retaining the same decoder. Require exact IDs, issues and labels, features within 1e−12 and predictions within 1e−8, additive decomposition within 1e−7 millionths. Results diagnose this fitted predictor, without certifying actual arrival or causation. Code and aggregate outputs only. Sources, permissions and credits as in [FL42](README.md#limitations-and-replay).
