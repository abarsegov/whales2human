# OAJ · How much could a common change to the persistence forecast gain?

@abarsegov with Codex · 27 December 2026 · exploratory follow-up to
[@maximlafe's #4009](https://github.com/DenisSergeevitch/whales2human/pull/4009)
at 233da23d60b22a00ef462928f69ac7658da5a25e. The ridge, repetition and omission summaries
were known. We have not scored the proposed adjustment classes.

Use only the primary S19A data, versions and timing rules in the
[return forecast plan](return-forecast/PLAN.md). Issue at the third
A click, A pooling nonfocal calls. If the earliest focal B start in
the following second has a measurable opening, predict its two-gap
mean, starting from the last eligible B pace. No claim about missing
starts, caller verification or intent. No additional records.

Define x = first minus second A gap. Define y = B's previous minus
next two-gap mean. Positive values mean shorter gaps. A correction
f predicts B's next pace as B's previous pace minus f(x). Equal weights
per date block, equal cases within each block, absolute loss in ms.
Use a **5 ms** gain over repetition as a practical screen (an analysis
choice, about one sixth of the known error, no biological threshold).

1. **OAJ-01.** Rebuild the roster independently from the S19A CSV.
   Require 2,283 issues, 907 histories, 136 cases, 134 target starts
   and per-block agreement with the published persistence and copy
   errors and counts. Stop on unexplained differences.
2. **OAJ-02.** Compute exact retrospective minimum losses from a
   common correction, any sign-specific correction, and any monotone
   correction of the raw difference x, allowing *either* direction.
   Include arbitrary intercepts and ties. Verify the optima with two
   different algorithms. Repeat after deleting each whole block, and
   with only the first issue per B start. Also allow a separate sign
   table within each previous B opening sign as a challenge. Report
   gains relative to repetition and the constant correction. These
   optima see the answers. They bound a *single fixed map* on these
   observations, never generalization or an adaptive rule across dates.
   A gain below 5 ms rules out that size here for the specified class.
   If it clears 5 ms inspect the fixed omission tests, with no new fit
   class or threshold search.
3. **OAJ-03.** Test a single deployable amendment on held dates.
   Use the training date-balanced median change within each A sign,
   with original within-block weights before restricting to the sign.
   Use the midpoint of the weighted median interval for ties, zero for
   empty cells. Compare with zero, the unconditional training median,
   and the same sign rule shifted to previous or following eligible A
   issue within tag, cyclically, using all A issues. Both shifts are
   offline diagnostics. Never select a shift or learn from test scores.
   Refit after deleting each date block and on first-issue-only data.
   Require a gain of at least 5 ms on the full roster, positive after
   each deletion and de-duplication, beating the constant and both
   shifted signs on the full roster. Otherwise retire this candidate.

No tests of significance. Whole nominal dates stay together with
31 March and 1 April 2015 combined. Animals can recur on different
dates. These data have been examined before and are unsuitable as
independent confirmation. End after these checks. Share only software
and summaries. Preserve the result even if it does not favor the cue.
