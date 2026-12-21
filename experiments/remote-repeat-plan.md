# Are overlapping S62R calls separate timing marks?

21 December 2026 UTC · exploratory check of #1056. The track
screen found 19 of 27 inferred listeners have overlapping own
calls. In CETI23-224 several tracks need almost half their calls
set aside for nonoverlap. At least one overlapping pair there
is 50 worksheet rows apart. The overlap screen used spans and
aggregate geometry. It did not classify repeated trains. This
check concerns repeat annotation inside a sheet, separate from
the author's search for unmarked clicks and merged rows.

1. In all 33 sheets, use local first-sheet line numbers from
   the hash-pinned #1056 parser. Inventory identical full trains,
   full near repeats, partial repeats, and other overlap without
   consulting estimated IPIs. A near repeat has equal count
   (at least four), corresponding times ≤5 ms apart for every
   click. A partial repeat has at least four monotone one-to-one
   matches within 5 ms covering ≥80% of the shorter train, with
   positive overlap. Identical timing takes priority over near
   then partial. Independently verify greedy match counts by
   dynamic programming. Show time differences, line separations,
   affected files and how many intersect each other in audio time.
2. Test similarity using local peaks, recomputed on channel-mean
   waveforms as in #1056. For each matched click compare the
   absolute maximum positions within [−2,+4] ms, and report full
   coincidence to within .2 ms on every match. Repeat matching
   with the second train translated by ±25 ms as a check for
   dense neighborhoods. Also show whether intervals of full pairs
   at 5 ms survive 2 ms timing and at 10 ms. Widening the screen
   alone cannot join two distinct emissions. No automatic deletion
   based on a near repeat or a partial one.
3. Only after these checks, intersect the pairs with each listener's
   own group, and with own versus cue. Count unique pairs, groups
   with any remaining overlap after collapsing only exactly identical
   timestamp tuples in each sheet, and how many calls are removed.
   If identical rows exist, retain the earliest worksheet line
   and repeat the original listener assignment and main fit on
   deduplicated sheets. Re-estimate clusters and roles after
   collapse. Compare support and fit with the original pooled
   result, events, O, E_own and jackknife. Show listener counts
   before and after. Check whether keeping the last copy instead
   changes timing or the main score. No new formal verdict.
4. Report what proportion of overlapping own pairs are exact,
   near or partial repeats and show how much ambiguity is left.
   If >50% of same-group overlap pairs are exact or full near
   repeats with all peaks coincident, demote the whole-track
   exclusion to a worst case. Otherwise do not ascribe the rest
   automatically to separate animals. Consider minimal exclusion
   sensitivity next, with repeated observations kept distinct
   from independent clicks.
