# Could four singleton dates hide within-tag timing information?

FL274 · 31 December 2026 UTC · @abarsegov with Codex.
[FL273](plan.md) missed its gate. The extra interval helped very
slightly on each of the three dates with more than one opportunity.
This is a follow-up chosen with that knowledge. Keep the original
verdict. A date with a single observation cannot distinguish the
effect of timing from a date intercept. Restrict this question to
the three tags with repeated opportunities (9, 4, 12). Keep the full
training support for the issue-phase/history predictor. No new data,
independent confirmation or test of exposure. Same Q, b, P, issue
phase and outcome. Use f=(Q−A)/(Q−b), as in FL273.

## Hindsight upper bound

For these 25 rows compute errors relative to FL273's held-out
history prediction. Give a rival access to every outcome and its
own arbitrary nondecreasing **or** nonincreasing function of f for
each tag. Include a free constant. Compare to the best constant
error adjustment per tag with the same hindsight. This isolates
within-tag ordering after removing any mean differences. Use
isotonic least squares with ties pooled and compare the optimum to
exhaustive contiguous partitions for each sign. No clipping in this
bound. It covers additive monotone residual adjustments *before*
any issue-time floor. Show RMSE reduction with tags weighted equally,
each tag and every omission. Recompute for all 432 schedules from
FL273, including the choice of sign and shape. This is a ceiling
for this class on this sample, never a deployable forecast.

## Transfer without looking at the held-out date

For each of the three tags, withhold its entire FL273 component.
Start from the untouched FL273 history forecast. Learn an additive
correction using both other repeated tags. For each training tag
obtain residuals by fitting the same history model with both the
outer and that tag's component absent. Subtract the mean residual
of each training tag. Pool with equal weight per tag. Fit a single
increasing and a single decreasing isotonic function. Use smaller
training loss, preferring increasing for ties. Interpolate linearly
at unique f values with flat tails. No test-tag centering. Clamp
the final prediction at Q. Score against unadjusted history at equal
tag weight. Print each transfer and omission. Rerun the complete
correction for all 432 admissible timing schedules. History uses
no timing fraction and can be cached.

Require ≥0.01 cycle improvement for both the optimistic within-tag
comparison and the actual held-out transfer, positive on each
transfer, and strictly beating ≥95% of schedules for each comparison.
Repeat on FL273's zero and strong planted corrections. Require a
tie with zero and the same gates with the strong signal. If the
calibration fails, stop at a sensitivity limit. A diagnostic on
three reused tags cannot establish a population effect. No adaptive
change of timing scale, penalty or grouping.
