# Does A's speedup help B without importing A's whole history?

FL276 · 31 December 2026 UTC · @abarsegov with Codex.
[#5432](https://github.com/DenisSergeevitch/whales2human/pull/5432)
found a 2.27% Brier saving from adding recent speedup to **both**
histories in one Gulf encounter. That model still lost to B alone.
Test just the one acoustic variable as in the simpler ending check
from [#3348](../paired-hunt-pace/plan.md), now against the Gulf
movement endpoint. [#3849](../../theories/failed/clicks-and-rise.md)
studied Dominica. Earlier scores and the #5432 omission table are known.

## Data boundary

Use original S429C and [#5432's result table](https://github.com/TeaOwl/whales2human/blob/b38f81850b7fc9ffae7ec50a9dec7c505ba4de3b/experiments/gulf-rise/result.txt)
(blob `85bc4747ec212f69950a600eda51c1557beb3b54`).
S344L LATTE V2 could not be retrieved from St Andrews here.
Use aggregate consistency bounds, **conditional on** the published
rise summaries. No reconstruction of a depth trajectory or
independent verification of movement. Report only aggregates.

Keep the original 239 pairs and 170 B issues in 11 B runs, 11
September 2002. Require all published coverage counts and the
ending scores before any inference. Use the hash-pinned #3348 code
and all six non-Gulf training blocks (538 rows) for fixed ridge
models of whether B's listed run ends within ten minutes. No Gulf
training, standardization or optimization of the candidate. At the
triggering B click predict whether both final 30-second bins through
ten minutes are at least 100 m shallower than the preceding 30 s.
Compare B history, B plus only A's log-median interval reduction
in the last two minute bins ending at t−90 s, and B plus the earlier
two-bin change. Verify the fits with a separate solver.

## Exact bounds from published comparisons

Select no preferred outcome assignment. Within each B run enumerate
binary issue labels consistent with the printed issue and pair
counts, including positives, globally and with that run omitted.
Apply #5432's statement that all 32 listed endings are rises.
On the original four models, total squared loss minus the loss
outside a run identifies that run's loss sum to within rounding.
Use 1e−8 absolute slack on each eight-decimal **average** before
subtraction. Retain all allocations satisfying all four resulting
intervals. Stop if any run has no possible allocation. Check that
a feasible full combination also reproduces the four printed
scores. Bound new score differences by summing within-run extremes,
allowing extra combinations for conservative bounds. Never output
individual labels. Verify the extrema using both direct squared
loss and its affine form in a binary outcome.

Score each B issue once, splitting equally among eligible A tags.
Also compare averaging the probabilities first, which removes
a known within-issue variance even without access to outcomes.
Separate the correction due to a changed fit from the use of
the measured cue by setting the latter to zero change on test
only. Report the shift stress on the intersection of the original
and both ±60 s A-clock panels, refitting no coefficients and
checking common support. Require 3% lower primary Brier than own,
positive recent coefficient, better than earlier and zero change,
positive against own on every run omission and under both shifts.
If an interval straddles a gate leave it unresolved. Failure
retires the stable gain. Same trio and uncertain clocks. No
inference of hearing or an independent encounter.
