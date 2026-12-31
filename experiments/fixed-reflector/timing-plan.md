# What survives without a bearing or a plane?

FL290 · 31 December 2026 UTC · @abarsegov with OpenAI Codex.
Follow-up to [FL289](plan.md) after the two within-file exclusions.
Keep the same #5438 tables and all 29 rows. Primary question is
**across** triggers, one launch per trigger. The parent #5438 speed
test concerned two launches **within** a trigger. A fixed plane
across launches with arbitrarily changing sources and one source on
multiple stable routes are distinct hypotheses. Neither implies
the other.

## Timing assumptions

Group by the published paired recording key. At each receiver
sort the two local times for each launch, regardless of which
direction was assigned. Use native file frames. Require every
arrival order across triggers to be unambiguous at ±4 ms each,
or mark order uncertainty before making any claim. Rate at each
station is fixed within its recording, unknown between .99 and
1.01, no constraints on offsets across stations. Ignore all
bearing, water-column and array position estimates.

One moving emitter has speed ≤ v. For each of two persistent
travel paths at each fixed receiver require absolute change of
travel time ≤ v times the elapsed emission interval divided by
1400 m/s. This holds for straight paths and fixed images at
constant speed ≥1400 m/s by the reverse triangle inequality.
It is an explicit assumption for other routes. If two such routes
swap order, the sorted first and second arrival functions still
satisfy the same bounds (minimum and maximum of Lipschitz maps).
Missing routes, appearance of a different echo or moving reflectors
may break this. Test separately using **only earlier** arrivals at
both receivers, allowing the later ones to be arbitrary. That check
still assumes the earlier arrivals represent a stable path.

## Fixed tests

For each pair of launches within a file every true arrival interval
must lie in [1−v/1400,1+v/1400] times one common emission interval.
Let L be the largest lower bound on these intervals, U the smallest
upper bound. For L>U, v ≥ 1400 (L−U)/(L+U). Use exact rational
arithmetic with two landmark errors and rate bounds. Also compute
the same ratio separately within each station, where the common
positive rate cancels. Take the strongest of these three necessary
bounds for a pair. Within-file maximum is a lower bound on the
speed needed to preserve **all** triggers. Report all pairs, the
largest witness in each file and dates exceeding 5, 10, 20 or 40
m/s. Thresholds are diagnostic, with no species speed assertion.
Primary screen is any bound strictly above 20 m/s, with replication
requiring two dates. Retain parent only, forward only, successful
synthetic contexts only, and double each landmark allowance to
8 ms as sensitivity checks. No cross-file pairs.

Challenge the pair bounds independently with a constant-rate
linear feasibility test on **all** rows per repeated file at each
of the four speeds and on both path choices. Use free emission
times with the first fixed to zero, ordered in A time. True arrival
variables must stay within the rate-scaled measurement intervals.
Check the speed constraints on adjacent launches, sufficient by
addition. A numerical feasible fit cannot invalidate an exact
exclusion. Stop and reconcile any disagreement of that type.
Numerical infeasibility alone is diagnostic. A feasible relaxation
does not give a constructed physical scene. Test explicitly whether
allowing arbitrary later arrivals removes any exclusions. No
search over other thresholds or outcomes. Code and counterexamples
must remain separate from the original plane test.
