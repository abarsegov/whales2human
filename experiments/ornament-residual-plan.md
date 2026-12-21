# Which changes account for the adjusted ornament association?

21 December 2026 UTC. Exploratory audit. #1034 reports 93 changes
for 150 eligible ornament labels vs about 79.9 expected after holding
position and the index coda's flag fixed. #115 previously reproduced
the analysis and controlled position. #392 already counted 15 ends,
48 same-role first flips, 30 other-role first flips, two of the latter
before the last click. #116 flags the greedy pairing rule. The missing
piece is how much of the *adjusted excess* is in each component,
especially after the final click. No new biological replication.

- Reproduce the published roster, flags and outcomes with the original
  S01 files and #1034 at 32781583. Use opcode parsing only, never load
  a Python object from the binary. Reconstruct independently in CSV
  order. Position categories and published flag from #1034. Preserve
  control selection including its future-label restriction. A block
  end at the index is a separate outcome. Otherwise take only the
  first changed flag among the next four excluding the final index.
  Split this into same local role, different role starting by the
  index coda's last click, or different role starting strictly later.
  Primary end is TsTo + Duration using source decimals. Compare to the
  sum of marked ICIs where complete. Show ties, recording changes and
  after-end cases with <250 ms separation. A changed pairing flag may
  be determined by a later coda and does not identify an actor.
- Compute O−E for each component under the same stratified label
  randomization as #1034 (position × index flag). Require exact
  additivity. For the strictly later different-role component give
  MH odds and the exact two-sided tail via convolution of independent
  within-stratum hypergeometric laws around the null expectation.
  This is a reference under exchange of marks, not valid independence
  of related calls. Show all date deletions, development through
  March 2015 vs later and the one-view selection from #1034.
- Retain a candidate different-role reading only if this component
  accounts for at least half the positive original adjusted excess,
  has positive O−E on each date split, stays positive under each
  single-date deletion and retains positive O−E after requiring a
  250 ms margin. Otherwise the allocation fails this stress test.
  Preserve the other components and counterexamples whatever the sign.
- Tests of design choices. Recompute the components restricting greedy
  pairs to different labels. Separately restore all non-ornament controls,
  then exclude controls by current and four preceding labels only
  (still use all eligible ornaments). Show a tighter stratification
  adding date to the original. No new p-value thresholds.
- Decompose the original ornamented observations by compatibility
  with an earlier same-role coda on the tag in (0,10] seconds with
  exactly one fewer click. Compare to #392's 61 unsupported. Allocate
  each stratum's expected changes proportionally to its number of
  labels in each compatibility class. This last split is descriptive.
  The published label rule can depend on later codas. Even a positive
  result here cannot establish a prospective signal or hearing.
