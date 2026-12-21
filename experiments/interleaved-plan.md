# Can two interleaved listeners account for the conflicting trains?

[The previous study](hidden-listeners.md) sorted each inferred
listener's calls by pulse interval. Even at four calls per half
the best threshold breaks only 19 of 31 within-listener overlaps.
The [reply on #1056](https://github.com/DenisSergeevitch/whales2human/pull/1056#issuecomment-7929035911)
names interleaved intervals as unresolved. This follow-up is
exploratory. Keep the same 33 recording pairs, 24 distinct-row
listeners, three roles and deficit D = E_own − O. The question
is whether **resolving timing conflicts** can erase D when the
pulse values of two listeners can interleave.

1. A vertex is an own coda. Connect two vertices if the interiors
   of their click spans intersect as in the previous analysis.
   Leave conflict-free parents intact. For each conflicting
   parent, separate its vertices into two groups to minimize the
   number of edges within groups. Each child must have ≥4 calls
   (stress test chosen because it allowed reversals), then ≥8
   as in #1056. Leave a parent intact unless this improves on
   its original conflict count.
2. Of those best partitions, choose the one minimizing the total
   within-child sum of squared audio pulse deviations from each
   child's mean. Tie-break by the sorted line list of the child
   containing the first conflict vertex in line order. Use exact
   arithmetic on the measured binary pulse values. This rule sees
   timing conflicts and pulse values but no cue fits. Rebuild the
   two clocks and report all three roles as in the original study.
   Does the stress-test outside role reduce D to zero or below?
   Report original exposure screens (≥100 events and ≥30 mean
   rotated exposures), D, HR and overlaps left. Require at least
   one conflict-resolving split with interleaved values to speak
   to this question. No selection of a new response window.
3. Generate 499 comparison assignments, uniform independently
   within each parent's best conflict-count partitions, ignoring
   pulse values. Use Python Random(10561221 + floor), sorted parents,
   same assignments for all roles. Count the assignments exactly
   by enumerating incident vertices and weighting by the numbers
   of ways to distribute isolated vertices. Check the count and
   pulse optimum against brute force on small groups and synthetic
   examples including a triangle, a chain and disjoint pairs.
   Report central 95% range, median, number with D ≤ 0 and fraction
   at or below the pulse-coherent D. No exchangeability claim.
4. Also seek a counterexample by combining each parent's lowest D
   among the sampled, pulse-coherent and unsplit options. Rebuild
   each such assignment, check against exact parent sums and report
   coverage. This deliberate optimization can establish an example,
   never a bound on all partitions. Interpret a positive D for
   the pulse rule separately from whether an erasing example
   exists. The optimized curves are not estimates of prevalence.
   Equally timed trains may be annotation errors, and no independent
   caller labels are created.
