# Would grading the correction by gap change rescue it?

FL250 · 31 December 2026 UTC · @abarsegov with Codex.
After FL249 on #5419. A binary rule differs from always-toward
only on line 3399 for any permitted alignment. That result leaves
the degree of shortening almost entirely untested. #2645 considered
the location of the longest gap on a different movement endpoint.
Same three paired S19A/S06 dates, same aligned rosters and forecast
clock as FL249. No new observations or fitted validation claim.

## A deliberately permissive bound

For each call set x = first gap / last gap (increasing in log ratio).
Use the #5419 ten-second travel projection B and sign d toward the
current presumed caller. Predict max(0, B + d f(x)). Let f be ANY
nondecreasing real function with f(1)=0. This permits steps, plateaus
and unbounded size while preserving the proposed response direction.
As a wider diagnostic remove the zero anchor. Use all original cases,
including repeated histories. Give a different function to every date
and every candidate clock, even choosing it from the true test targets.
This upper-bounds performance of any one transferable member in this
family, regardless of how its strength might have been trained.

Minimize absolute error exactly up to floating roundoff by ordered
dynamic programming on the piecewise-linear breakpoints, enforcing
equal outputs on tied x. Check with a second method on nominal and
extremal configurations, including clipping, ties and planted cases.
Compare the equal-date error of the oracle to travel, to the fixed
recent-motion comparator (twice five seconds of travel), and to the
best constant signed shift per date. For each contrast use sharp
paired extrema over FL249 cells with free offsets by date. Compare
the anchored class after each single-date omission. Require at
least 0.05 m gain against recent motion and against the adaptive
constant to count as practically interesting for the oracle, on
the scale of the observed travel vs recent difference. Bound failure
against either at all alignments ends this question. Otherwise
run a separate held-date test if simultaneous improvement is feasible.
A feasible oracle using target depths cannot show prediction, and
an impossibility under monotonicity cannot rule out a different
representation or an effect on another endpoint.
