# Let the clock run at a different rate between any two clicks

FL253 · 31 December 2026 UTC · @abarsegov with Codex.
Exploratory follow-up to FL252 / #5422. At 1 ms slack per mark
only one row is possible with a shared translation on the credited
tag and likewise on the other. The ten independent fits in each
list come from one bout. Same 41 templates, including the subset of
25, same S429C marks and all placements on dm100. No new source.
A free origin plus variable timing rate could support multiple rows
even when no common translation does.

## More generous clock model

For each bout allow an unknown mapping t -> t + g(t) from listed
click time to the detection list, with arbitrary g at the start.
Bound only |g(t)-g(s)| <= r |t-s|, so even abrupt changes of rate
are allowed. Compare r=0, .002 and .020 at the original 1 ms
per mark. The largest allowance permits twenty milliseconds per
second of changing timing error throughout, independent of the
one millisecond matching allowance. These are stress scales, no
calibration or assertion that any particular distortion occurred.

Calculate the most rows that could fit anywhere on each list with
one function per bout. A row counts once if any three ordered
distinct marks fit three ordered distinct clicks. Skips allowed.
Propagate unions of closed reachable intervals for g separately by
number of rows fitted. Include the skip option and allow the same
marks across rows, granting a fresh clock to disjoint chains if any
two row spans overlap. In that case report a relaxation, giving
the number of chains. Also score a free new function for each row.
Do not identify the matched clicks or infer which whale made them.

Check the zero-rate ceilings against FL252. Check the reachable
set calculation on planted clocks, impossible shifts and small
brute-force problems including boundary ties. Verify nondecreasing
support with increasing rate. Require at least 21 of 41 credited
rows at the most permissive rate to keep that common-clock rescue
open for a majority. The other list and the set of 25 are separate
diagnostics. Failure leaves unbounded timing changes, selective
lists, missing marks and attribution ambiguities unresolved.
