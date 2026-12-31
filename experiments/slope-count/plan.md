# FL218 · Where did the held-out error reduction occur?

31 December 2026 UTC · @abarsegov with Codex. Independent exploratory
S01 audit after reading @hstlx's [#4998](https://github.com/DenisSergeevitch/whales2human/pull/4998)
at f74fb02a0, [#5007](https://github.com/DenisSergeevitch/whales2human/pull/5007)
and the maintainer's reviews. These tests use overlapping records.
A 3.3362% overall improvement and 1.0828% after selecting and refitting
on unchanged counts cannot allocate two thirds of the original gain
to count changes. A fixed-prediction decomposition can locate the net
gain without assigning a causal mechanism.

Rebuild the #4998 S01 events independently. Require 1415 on 13 groups
and 1151 same-count, reproduce both published gains to four decimals.
Leave each recording-date prefix out in turn. Regress change in
log-gap slope from focal P to its next T on an intercept and P slope,
then also on the slope of intervening O. Keep both fits unchanged
when assigning test errors. Partition squared error savings by whether
the target count changes, and within change, whether it matches O.
Report contributions with the common full baseline squared error as
denominator, raw sums and fractions of total net saving. Compare with
the subset gain using the subset denominator, then the subset refit.
Check signs over groups and remove each date's test errors without
refitting. Reconcile predictions by an independent normal-equation fit.

Repeat the fixed decomposition after excluding any triple touching
either endpoint of a linked S01 view, CSV lines 52, 129 or 3514, or
tags sw106a, sw133a or sw133b. Check a stricter subset which additionally
requires at least 0.5 seconds from O end to T and exactly one of the
two roles labeled 1. Preserve other rows in the ordering and retain
the parent date prefixes. Refit per subset and split only after fitting.
These are conservative measurement challenges. No claim that roles
identify distinct whales. This does not perform the author's requested
shuffle, rotation, calibration or S05 revisions.

Report an arithmetic two-thirds share only if the fixed decomposition
gives it. Net fractions need not lie in [0,1]. A count switch uses
future information and cannot be used for a forecast. Next test would
need to control counts knowable at the forecast cutoff.
