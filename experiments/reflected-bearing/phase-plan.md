# Does the 0.4 s overlap veto distinguish coupled arrivals from a busy bin?

FL286 · 31 December 2026 UTC · @abarsegov with Codex. Diagnostic
after FL284 on the same recordings. The [#5430](https://github.com/DenisSergeevitch/whales2human/pull/5430)
coincidence check dropped 25 of 29 cases in the primary [reflection
comparison](plan.md). A long coincidence window around frequent
clicks may classify even unrelated phases as overlapping. Conversely,
echoes and common sources might align more precisely. Assess how
many of the exclusions the recorded rates and within-bin timing
could explain without changing any beam or track. No new arrivals
will be interpreted as verified direct paths.

## Fixed analysis

Use the same four 15 s bins before onset for each of the 12 Jordan
and 17 Savannah cases passing the two main geometric screens.
Use the 20° tracks including all post requirements exactly as in
[reflect.py](reflect.py). A picks are all usable picks in the fixed
six-degree beam cap. B picks are all members of the tracked second
cluster in that bin as in #5430. For each issue compute the fraction
of B picks within ±0.4 s of any A pick in their bin. The observed
veto is ≥50%. Require exact agreement with the previous fractions
and 10 and 15 vetoes at the two sites. No other selection.

Cover each bin by the union of the ±0.4 s intervals around A,
truncated at both edges as in the original screen. Hold A fixed.
Move all B times by the same phase modulo 15 s in each of the
four bins of one issue, preserving their counts, spacing on a circle
and their relative phases. Integrate uniformly over a full circle
using all interval crossings. Endpoint ties have zero length in
the integral. At the observed phase use closed intervals directly.
Independently check the expected fraction against the sum of
covered lengths weighted by B count. Verify the veto probabilities
by integer counts over a 4096-point midpoint grid, allowing one
grid cell per discontinuity. Show the expected number vetoed vs
observed in each site. No assumption of independence across issues.

Measure the observed fraction minus this expected fraction and
the observed veto indicator minus its expected value. Average
equally over cases per recording start date then over dates within
site. Also check ±0.04 s with the same rules and same issues as a
narrower measurement, retaining the 50% indicator as a diagnostic.
Require at least three dates per site. Call the broad veto selective
for timing only if it adds at least .20 to the veto rate, the
overlap fraction exceeds its phase expectation by at least .10
and both differences stay positive in every date omission on
both sites. Require positive excess overlap on both sites for the
narrow check. Otherwise keep timing specificity unresolved.
A phase shift can destroy shared activity trends or onset locking.
This control does not justify assigning an individual pick to
another animal or an echo. No p-value or behavioral replication.
