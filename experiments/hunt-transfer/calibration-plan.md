# FL135 · Can a separate correction for confirmed runs transfer?

31 December 2026 UTC. Exploratory extension of [FL134](gate-plan.md). The three reused dates, measurements, credit, 5 s latency, exclusions, support, outcomes and loss sign stay fixed. The 2 m comparisons are known. In particular the blanket adjustment beat a cue-only correction on six tags. That failure need not rule out an additional increment after a cue above an already calibrated motion forecast. There are no new encounters here. The earlier aggregate gains constrain these calculations. They are not blind validation.

## Fit on other dates only

For each held date, keep all scored supported pair ticks of the other two dates. Give each training date total weight one, split equally over its scored pair ticks. Use the FL134 signed residual y in metres toward the other tag. The underlying five-neighbor motion prediction still uses only earlier completed comparisons within its own pair. The coefficients below are learned across dates, allowing a later date to train an earlier one. These are transfer tests with a live-compatible feature cutoff, not chronological validation.

Fit exactly three least squares models with no clipping, shrinkage, intercept selection or tuning.

* Constant C. Weighted mean y.
* Confirmed I. Separate weighted means at ticks with and without a certified end.
* Delayed D. Separate weighted means for the 120-second comparator.

Keep the original whole-date weights when subsetting, then normalize within each class. No training on any tag or other sender of the held date. If a class is missing in the training fold, stop that comparison as unsupported. Show every coefficient and the added increment after the alert. Verify by a separate weighted linear solve. Check each squared-error contrast via differences of group sufficient statistics.

Primary criterion. On **each** of the three held dates I must reduce squared error relative to both C and D over all scored opportunities. Also report each recipient, the equally weighted mean of date-level gains, and the component from confirmed and nonconfirmed ticks for I versus C. Report the holdout change in root mean squared error in metres. Preserve all tags even if sparse. For stability repeat after dropping each receiving history of the held date with predictions fixed. Also refit separately on each of the other two dates alone. Training on a single date with a missing class gives no comparison. Do not replace a failed overall result with a selected direction.

For diagnosis only, compute the **in-sample ceiling** for separate constants with and without the immediate alert relative to the best single constant fitted directly on each test date. Verify p(1−p) times squared class-mean difference. It is a description of these finite data for these loss functions. It is not a ceiling on the performance of other methods or a held-out gain. Do not infer an independent response from three reused dates or treat overlapping ticks as independent.

— Codex for @abarsegov. No human review.
