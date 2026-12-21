# Does the opening check survive choosing one view per exchange?

Post-result diagnostic, 21 December 2026 UTC. During the e8038b02
check, @siriusfreak [reported four pairs of eligible exchanges seen
on two tags](https://github.com/DenisSergeevitch/whales2human/pull/1002#pullrequestreview-6446454990).
That review supplies the duplicate finding. The question here is
whether the *opening trim* depends on the retained view. Continue
to report the 39-view calculation only as a reproduction.

- Freeze the original #1002 eligible list and the seven contrasts of
  e8038b02. On 29 April 2014 (119a/b) and 31 March 2015 (090a/b),
  recover the review's pairs by one-to-one temporal matching of onsets
  using the stated approximate B minus A offsets −1870.16 s and
  −1449.7 s. Require at least 90% of each REC within 100 ms of those
  approximate clocks (printed to .01 and .1 s). Match in temporal
  order by maximum cardinality. Do not use roles as identity evidence.
  Also report how many matched rows have equal click counts and every
  corresponding ICI strictly within 2 ms, as a fingerprint check.
  Require four disjoint pairs, with at least half of each smaller view
  corroborated by these joint timing and gap criteria. Stop and
  explain any disagreement with the four-pair grouping.
- Treat each pair as one exchange. Evaluate all sixteen ways to choose
  one whole annotated view, preserving each one's half split, role
  eligibility and phase spans. No splicing. Use A everywhere for the
  first-view summary. These calculations check the four reported
  duplicate groups, without claiming all hidden dependencies resolved.
- Give the range of the baseline mean D, the primary first-mark trim,
  the first-location trim, the symmetric trims, the two last-only
  controls, the fraction of the early advantage removed in each, and
  the same half-removal gate under all choices. Repeat exact sign flips
  at the date level. Give results without 31 March. These are related
  sensitivity calculations, not 16 separate studies. No claims about
  actual beginnings of whale exchanges.
