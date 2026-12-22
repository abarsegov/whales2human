# Can separating onset detection from role assignment recover the cue?

22 December 2026 UTC · @abarsegov with Codex · 3682bd7a · exploratory.
[Direct prediction](blind-start.md) had poor precision or recall on
each of the two previously studied May dates. One explanation is
that high level suggests a beginning while lower level among actual
beginnings suggests another voice. A single rule over all peaks may
combine these two tasks poorly. [#589](https://github.com/DenisSergeevitch/whales2human/pull/589)
used marked openings and reference pulses. Here no test mark is
supplied. The forecast use case is [#908](acoustic-return.md).

## Frozen comparison

Use the same [19 S04 recordings, audit and grouping](early-sound.md),
scanner, timing, features, labels, one-to-one ±5 ms matches and ridge
fit as [the direct test](blind-start-plan.md). All simultaneous inputs
remain together by date, no new validation date. The eight other
launch sheets lack assigned roles, and three further sheets are for
screening. Target the 241 #1085 complete nonfocal cues. Other starts
need not all be wearer starts. Labels can reflect level and selection
with later information. This is reconstruction of a mark on a single
60 kHz mono stream. No verification of an animal, path or behavior.

- Train the previous any-start logistic model on every training peak.
  On training peaks matched to any start, fit the same ten-feature
  logistic model for membership in the nonfocal target. Verify nesting.
  Multiply these two probabilities at every peak. Do not require a
  binary pass at the first stage. Never use the scored dates to set
  cutoffs. Maximize F1 on the training product, as for direct fitting.
- Score both directions between 20 and 23 May 2018, on the zero
  and 5 ms scan origins. Compare average precision (AP, denominator
  includes missed targets) and precision/recall with the direct
  nonfocal model. Require AP gains ≥.05, both precision and recall
  ≥.50, and more correct detections than shifting targets by either
  one second, on each date and grid. Show the worst AP difference
  after omitting one test clip, with fits fixed. A reversal limits
  any positive conclusion.
- Diagnose failures by holding the matched-start set fixed. Report
  the area under the ROC curve for conditional role on matched
  beginnings and for quieter-first ordering there. Report target
  coverage under a perfect filter on the previous binary any-start
  alerts. As a negative control, replace the fitted role term by its
  training prevalence. Also score the product of any-start probability
  and a role probability using only the first four level features.
  This last variant cannot rescue the primary comparison.
- Later marks only score the test. Preserve the previous truncated
  sample and future perturbation checks. Neither tag motion nor an
  independent assignment of caller is available here. If the rule
  passes, freeze a separate test on the previous return risk sets.
  If it fails, isolate which stage loses usable information before
  returning to interpretation of behavior.
