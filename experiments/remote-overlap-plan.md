# Do internally overlapping listener tracks carry #1056's shortage?

21 December 2026 UTC. Exploratory diagnostic. #1056 already reports
20 event starts versus 33.03 expected at the same elapsed times,
HR .437, encounter jackknife .230–.832 and a lower rotation p of
.002 in its follow-up plan. In a separate label check on 19 S04
tag recordings, 8 of 12 inferred listeners had overlaps within
their own group. The sensor setting and annotations differ. No
assumption that those rates carry over to the remote recordings.

## Hypothesis and controls

The apparent shortage may be carried by groups that cannot easily
represent a single sequence of nonoverlapping codas. Unlike the
interval-level exclusion for a next start before the preceding
coda ends, remove the entire implicated listener including all
its otherwise usable intervals. Keep all other listeners, roles
and clocks frozen. In particular do not shift calls to a different
identity. This is a retrospective sensitivity to track composition,
not a prospective selection rule.

1. S62R 33 sheets and WAVs, same hashes as #1056 at febfb205,
   exact listener rules, own-cycle.py from #465 at 82356744.
   Require 1,184 calls, 16 recordings with a listener and the
   published O, E, HR and jackknife to printed precision. Verify
   all hashes. If a file cannot be recovered do not replace it or
   report a partial timing effect as the full comparison.
2. Before examining which listeners contribute a shortage, find
   overlap within each primary own group using its first and last
   annotated times. Primary screen excludes listeners with a
   strictly positive overlap. Repeat excluding only listeners
   with overlaps >100 ms, and only those with a pair meeting all
   of the following geometric checks from the S04 test: >100 ms,
   ≥2 clicks of each inside the shared span, every within- and
   between-train click separation >15 ms and unequal counts or
   some corresponding gap difference >2 ms. No signal threshold
   or label assumed. These are checks on marks. A single whale
   could interleave trains, or echoes or errors could overlap.
3. Tabulate minimum own rows to omit for nonoverlap and check
   using both interval scheduling and a second calculation.
   Compare the number of events and encounters, O, E_own,
   E_rot and the additive shortage E_own − O on each side of the
   split. Keep all rotation offsets from the original 499 draws
   when restricting risk sets. They do not couple across listener
   labels. Check that retained risk sets equal a rebuild on the
   retained listeners and independently recount the binary cue
   column on the observed clocks. Show the result after dropping
   entire recordings with any primary overlap too.
4. Report refitted hazard ratios and encounter jackknife bounds,
   plus every single-encounter omission range when estimable. No
   new rotation p-value or formal verdict. Test the original 100
   events and E_rot ≥30 evidence floor, and the three-encounter
   gate separately. Undefined or constant cue sets are support
   failures, not estimates. No threshold changes.
5. Count concentration as material if at least half the pooled
   shortage is on primary-overlap tracks. Evidence against a
   dependence on these tracks requires that after removing them
   retained O<E_own, HR<1 in the retained set and on every
   estimable encounter deletion, the floor and coverage still
   hold, and at least half the original shortage remains. If
   the clean subset loses volume, distinguish that from reversal.
   Multiple listeners can use one recording. Zero overlap cannot
   prove identity, and no split proves a behavioral response.
