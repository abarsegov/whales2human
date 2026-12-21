# How much do shared credits set the pulse-interval reference?

21 December 2026 UTC. Exploratory measurement audit. The new #465 discussion reports whole-tag
sw119a/b signatures of 2.942 and 2.925 ms. #747 reports 3.150 and 2.933
using only unmatched rows, with one row on B. Is it necessary to discard
all matched codas to move those signatures apart, or could doubly credited
calls alone account for the apparent proximity? Neither statistic is a
direct reference recording of one identified whale.

## Fixed test

- Use #465 own_cycle.py at 82356744, exact rational median of a row's
  valid pulse intervals, then median over all credited wearer rows with
  a value. Ten valid wearer rows required. Recreate 805 near (within
  .10 ms, inclusive) out of 2,302 complete other rows on case tags,
  and the published near-removed hazard ratio to three decimals. Use
  #979 aba961f2's two-tag matches with its hour allowance for 119a/b.
  Check row IDs against both loaders. Retain singles and all other rows.
- Recompute both signatures excluding *only* the 37 conflicts from
  reference formation, assigning them all to A alone, all to B alone,
  and assigning each exactly once with different assignments. Preserve
  the original outcome labels, signal set and denominators. This tests
  contamination of the reference alone, with no newly invented calls.
- Give sharp lower and upper median for each tag acting separately
  when conflicts may be kept or removed. For each possible retained
  count choose the smallest, then largest, eligible values. Restrict to
  counts with at least ten in the final reference. Verify each bound by
  construction and against exhaustive subset enumeration on synthetic
  cases, allowing missing values, ties and parity changes. Do not
  subtract extrema as if jointly attainable. For each endpoint, assign
  complementary credits to the other whale, and report both medians.
  A single joint example with both valid and >.10 ms apart refutes
  necessary closeness. Otherwise report the available bounds only.
- Where the original #465 sample actually includes these tags, give
  exact counts of near vs far, number of changed cues and the HR
  with near cues removed for all stated joint examples. Rebuild just
  the first exposure column, leaving all concurrent counts, wearer
  starts, duplicate flags and risk sets fixed. Check for any change
  in *scored exposures* as well as in the tag table. Descriptive
  sensitivity only, no fresh permutation or threshold selection.
- A separate reproducibility check within the same calculation. The
  recent #465 overlap comment reports 791 near, 1,507 far among rows
  with IPI. Report the effect of changing exact arithmetic to binary
  float medians (starting with the raw fields or after row medians) and
  the same inclusive cutoff, and separately a strict
  cutoff. Do not infer the author's implementation from agreement.
  Leave the overlap comparison itself to its owner.
