# Check the reported clock approximations against the shared onsets

21 December 2026 UTC. Follow-up to c78e69b0. Its grouping check
found three pairs under the review's printed offsets and stopped,
before scoring any one-view alternatives. Keep that result. There may
be clock drift, an ambiguous nearest match, partial coverage or a
different definition of overlap.

- On the same 39 REC views, list same-date opposing-tag combinations
  for 119a/b and 090a/b whose time spans overlap after the printed
  offsets with 1 s slack. Include all original marks, regardless of
  role or which half they belong to. No adjustment to who is eligible.
- Keep the original timing tolerance .100 s, 90% of both views and
  fingerprints on at least half the shorter stream. Estimate a local
  offset solely from candidate matches with equal click counts,
  corresponding gaps differing by <.002 s and time differences within
  1 s of the printed offset. Require at least four fingerprint
  matches. Use the median B minus A time over such pairs. Report counts
  both at printed and local offsets. No search on co-onset outcomes.
- One-to-one time matching now maximizes count, then fingerprint
  agreements, then minimizes total absolute timing discrepancy.
  Preserve order. Cross-check cardinality with the greedy two-pointer
  algorithm. Disclose all qualifying pairs including failures of the
  earlier screen. Compare the fitted offsets with those printed in
  review. With exactly four disjoint qualifying pairs only, run the
  original c78e69b0 sensitivity unaltered. Otherwise stop the four-pair
  comparison and report the mismatch and the timing information needed.
- Use the same clocks for grouping only. Leave all within-recording
  times untouched. Recovering the reported groups cannot prove a
  single common source for every pair of marks.
