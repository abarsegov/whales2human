# Does the one-reading restriction decide the loss to B?

FL283 · 31 December 2026 UTC · @abarsegov with Codex.
Post hoc mathematical challenge on the same four S160W pairs.
In [FL282](plan.md) even the optimal recency correction lost
to B alone under all four [treatments](clarification.md).
This could be a consequence of bounding the effect size.
Keep the exact issues and out-of-group predictions of limit.py
(7af2f9aa8). No relabeling or refitting changes. The primary
comparison remains the filled panel with 67 issues.

Allow any centered, nondecreasing **linear** set of five minute
weights. Keep the same adjustment direction (subtract the weighted
flag sum), clipping only after adjustment. Remove the upper bound
on the sum of the four nonnegative adjacent increments altogether.
Compute the exact most favorable equal-group MAE gain over count,
the remaining gap to B-only MAE and the individual group gains at
one such optimum. Repeat on original and the two exclusion panels.
The question is whether **even this upper bound** is strictly
worse than B alone by more than 10⁻⁷ under each treatment. If any
panel can tie or win, reject that blanket conclusion. Independently
state whether .05 readings are reachable on each panel. No claims
about other models, joint feasibility, a useful fitted rule,
significance or a causal effect.

## Exhaustion and diagnostics

Split the nonnegative orthant at each forecast's unclipped value
of 0, observed count and 15. Each cell is a pointed polyhedron,
including unbounded cells. Its linear loss is bounded below, so
some vertex attains the minimum. Enumerate intersections of four
independent planes, no cap. Use the same 1e-9 feasibility tolerance
as in FL282. Rows of the coefficient matrix become integers after
multiplication by five. Group parallel cuts and skip singular sets.
Recompute the determinant and inverse numerator using integer
arithmetic (or rounded integers verified by matrix multiplication).
Check winners by directly constructing five weights and clipping
each prediction. The unrestricted gain must be at least the
span-one maximum. Report the span of one winner, without any
claim it is the minimum span.

As a looser check, allow a separate arbitrary scalar adjustment per
distinct five-bit pattern, fixed across groups, with no adjustment
on the all-zero and all-one patterns. For each pattern separately
choose among 0 and the shift values which put any of its predictions
at 0, the observed value, or 15. Check the bound hierarchy.
For additional perspective show how much of the original count
model's disadvantage to B occurs on invariant histories. All these
scores use the test answers. They delimit a model family and must
never be proposed as out-of-sample estimates.
