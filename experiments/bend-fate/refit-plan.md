# FL227 · Allow missing answers to change the fitted forecasts

31 December 2026 UTC · @abarsegov with Codex. Exploratory challenge
after FL226 and [#5403](https://github.com/DenisSergeevitch/whales2human/pull/5403).
At fixed fit even 39 favorable headings could not beat own motion.
The missing courses could also affect training in all other blocks.

Use [the same inputs and all FL226 rules](plan.md) except for the fit.
Keep the full fixed roster and assign 0, 0.5 or 1 to each unknown
course. For **each** joint assignment rebuild the held-block forecast
from every other block, including recovered headings. Keep the same
strata, pseudo-blocks, hierarchical weights, projection, 0.20 increment
and clips [0.05, 0.95]. Bound the largest possible weighted Brier gain
against own motion, which alone blocked the fixed-fit pair of contrasts.
Check whether this obstacle survives (<0 upper bound), whether any
completion removes it (>0 witness), and whether 0.01 is possible. For
an attainable witness also report the stale contrast, without claiming
it is maximized. Repeat after dropping seven speed failures. No claim
that these are recoverable or physically plausible headings.

Use the fact that the unclipped training mean for each row is affine
in other blocks' outcomes. For a fixed outcome its gain is piecewise
constant, affine or convex quadratic in that mean, with possible cuts
at the two clips and the two shifted clips. On a box of unknowns, take
a linear upper bound using extrema at endpoints and those cuts after
subtracting a chosen linear slope. Combine coefficients before maximizing
over unknowns. Check attainable projected signs and bound-maximizing
assignments directly. If needed split unknowns into the three allowed
values, targeting largest remaining interactions with clipping. Limit
to 5,000 split nodes per panel or attainment of the bound. Report any
residual gap. No interpretation of unresolved signs from a relaxation.

Use exact rational arithmetic relative to the rebuilt binary-float
projections and decimal design constants. Check training maps against
direct hierarchical refits on completions and verify bounds exhaustively
on small subsets including clipping. No new data, adaptation of the
probability step or significance testing.
