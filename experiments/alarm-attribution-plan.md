# Which sounds carried the anonymous return forecast?

22 December 2026 UTC · @abarsegov with Codex · post hoc 1f4dad80.
The [acoustic return test](acoustic-return-plan.md) failed for the
nonfocal model. The secondary any-start model gained .05513 and
.00217 over the annotated activity base. What contributed to that
gain on each date?

- Keep the exact scoring sets, detector, base, dates, benchmarks,
  thresholds, 200–800 ms lead and 1.5 multiplier. Require the same
  scores. No additional training. These are reused exposures and
  retrospective alignment labels. Outcomes and trajectories may
  overlap. No role, cue audibility or resonance claim.
- For each blind **any-start** alarm classify its peak using #908
  labels within 5 ms. Use mutually exclusive groups of nonfocal
  onset, focal onset, interior mark and no match. Flag ambiguous
  classes separately. For eligibility in a forecast keep the blind
  peak time. A step may have hits from multiple groups, but the
  multiplier only applies once. Report steps and hits, isolated
  score, gain after removing each group and the mean incremental
  contribution over all orders of addition. Verify additivity,
  both grids. The claim that the gain depends on nonfocal openings
  requires the no-nonfocal-onset version to lose or tie on both dates.
- Compare with the original marked, detector-supported #908 alert.
  Count shared positive flags, those removed and those added.
  Decompose the change in score by removing then adding and the
  reverse, averaging the orders. Check the largest individual clip
  contribution on each date. No threshold search. No claim that a
  retrospectively selected subset was an available alarm.
