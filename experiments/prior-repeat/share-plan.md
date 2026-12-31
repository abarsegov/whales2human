# All borrowing shares, without optimizing a clock on behalf of the whale

FL257 · 31 December 2026 UTC · @abarsegov with Codex.
Implementation note for the follow-up at the end of [the earlier
plan](plan.md). FL256 failed to find a uniform winner. During
that calculation #5425 opened independently. It also compares
previous timing on these two dates and adds three other dates,
a two-sided interior comparison and future labels. Leave those
extensions to that contributor. This analysis addresses the full
continuous range of weights in the current shortening forecast.

Use FL256's coefficients and fixed sample of 83. Current, prior
with own fallback and always use the same fraction w in (0,1]
of the difference between the caller and companion quarter changes.
Own uses zero. Require strictly lower burst-weighted absolute loss
than all three rivals on *each* date. Provide the union over clocks
for each date and intersect across dates. Also ask about a win for
all clocks. As a diagnostic repeat with actual three-call support
only, re-forming bursts as in FL256. No selection across panels.

Keep binary64 speeds and take their residuals and differences as
exact rationals for this sensitivity analysis. For each clock,
sweep the breakpoints in w, including any changes of comparative
sign between consecutive residual zeros. Verify the half step and
right derivative across clocks. Cross-check selected interval
boundaries and synthetic cases using an independent direct rational
calculation. If feasible, report an example strictly inside all
winning regions at selected offsets and its margins. Such settings
use the answers. No predictive validation or causal inference.
