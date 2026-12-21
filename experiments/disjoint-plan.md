# Can a minimum set of own-call omissions erase the remote shortfall?

21 December 2026 UTC. Exploratory stress test of #1056 after
[exact copy removal](remote-overlap.md). We already know that
20 starts versus 32.363 expected become 11 versus 13.863 on
discarding whole groups with internal overlaps. That selection
loses both support thresholds. No new claims of significance.

## Estimand and rules

1. Use the same 66 verified inputs, exact-first deduplication,
   pulse groups and #465 code as in repeat_replay.py. Reproduce
   the distinct-row design (188 events). Freeze the 24 original
   distinct-row listener centres and each group's cue and unknown
   assignments. This tests errors in a group's own membership only.
   A mark omitted here can still cue a different group. Do not infer
   that the remaining rows were made by known individual whales.
2. Per listener, retain every maximum-cardinality collection of
   complete own rows with no positive span intersection. Touching
   endpoints allowed. Stop for incomplete own rows. Require distinct
   line IDs within group. Enumerate by interval scheduling with all
   ties. Cross-check by an independent conflict graph recursion.
   Report total combinations, counts and exact extremum witnesses.
3. For each possibility rebuild clusters, own and other clocks,
   risk sets and censoring. Primary treatment moves an omitted row
   to unknown (only its start can censor, strictly between E and stop,
   no clock or cluster contribution). Alternative removes the mark
   entirely from this listener. Do both with the set of listeners
   held fixed, then with groups below eight retained own rows excluded
   as a sample-size sensitivity. Do not refit pulse clusters.
4. Exact target is the smallest and largest sum of E_own minus O in
   the same [0, 2 s) window, plus event count bounds. Use rational
   arithmetic and additive group extrema. Verify by rebuilding both
   extremal datasets together across listeners, with lexicographically
   first omitted line numbers for ties. Compare full and per-group
   designs. Report the #1056 adjusted HR at these endpoints only.
   They do not bound adjusted HR. Repeat the shortfall bounds leaving
   out each contributing encounter. No refitted p-values.
5. A nonpositive lower bound provides a counterexample to a necessary
   shortfall. If strictly positive for all full variants, report the
   minimum share of the original 12.363 shortfall retained. Treat
   robustness to removing one encounter separately. Report event
   floors and any losses of groups. This deterministic check cannot
   re-establish the #1056 decision rule or validate a caller.
   If the shortfall survives, attempt a separate sign check for the
   profiled adjusted coefficient across all admissible datasets.
