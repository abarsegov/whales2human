# A gap without seeing the run end

FL269 · 31 December 2026 UTC · @abarsegov with Codex.
FL268 found a gap exceeding two pre-issue periods after every
matched non-adjacent end in this graph. That conditional check
can succeed even if the label simply marks exactly such a gap.
The earlier uncovered-time score integrated out to 15 s and
can miss a late break. Here the endpoint uses no printed end
or feeding label. We still use the published run labels to
construct the roster. Same used data and known comparisons in
[FL268](joint-plan.md) and [FL224](coverage-plan.md).
No independent test, or claim of an independent extraction.

## Freeze before reading new scores

Use the identical 31 links and prior median period P on each
side separately. For each window, count a hit if ANY listed
detection from issue to +15 s inclusive is followed by a gap
strictly greater than 2P. Test each such detection regardless
of any other labels, or later resumption. The decision uses a
variable amount of follow-up bounded by +19 s. As in FL268
require list coverage beyond the last deadline on every window,
stop if missing. Compare with the fixed +15 s deadline by only
allowing starts in [0,15 s − 2P]. An additional, explicitly
retrospective diagnostic admits the last detection strictly
before issue too, provided the deadline falls after issue. Use
+15 s for the deadline in that diagnostic. Primary detections
have finite depth. Repeat the main endpoint adding every listed
time on the same tags, without changing histories, P or links.
Check all windows by a direct search for detections during the
next two periods. Unit fixtures include equality and both edges.
Mask labels for scoring, then partition the primary outcome by
non-transition, adjacent and no printed end within 15 s. Count
distinct underlying printed non-transition ends versus windows.
Any disagreement with the ±.5 s test may reflect a start after
the +15 s cutoff. Check it explicitly.

## Decision

Print paired counts at minimum cost, exact bounds across all
maximum assignments by two methods, by-group contributions,
leave-one-group-out and pivot deletion with rematching on both
the original and one-period capped graphs. For a robust positive
require ≥12 slots, three groups, a closest excess ≥2 windows,
positive after each deletion and over all capped assignments.
Also require a positive closest excess outside 2005 with a common
15 s deadline and for the all-times repeat. No rescue by switching
rules. Even a pass concerns recorded pauses, with unresolved
source identity, missed detections, shared clocks and exposure.
