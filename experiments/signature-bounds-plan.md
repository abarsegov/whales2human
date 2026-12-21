# Could a reference change or an equality decision alter the scored contrast?

21 December 2026 UTC. Diagnostic after c421b7a5. Its eight reference
examples changed no scored entries. It also found 29 exact boundary
rows in #465. Neither treating all 29 as far nor binary arithmetic
restores the original timing deficit. Could intermediate choices do so?

Use the unchanged #465 default roster, 996 pauses and 959 events,
same ten-row minimum and reference-only variation. No new outcomes.
Leave the two nuisance covariates and every comparison time unchanged.

1. Vary the sw119a reference over the **entire interval** between its
   sharp minimum and maximum, a superset of all medians. Evaluate exactly
   at each cutoff induced by an available coda IPI plus or minus 0.10,
   and once inside each neighbouring open interval. Compare the full
   binary cue arrays and report counts even if the HR is invariant.
   sw119b contributes no risk sets. Independently confirm which complete
   other endings could ever enter any scored sw119a window.
2. At the original all-tag references, allow the 29 other calls at
   exactly 0.10 ms to be classified either way **one call at a time in
   any combination**. Build the OR of affected risk entries with all
   indisputably far cues retained. Count unique influential rows and
   affected event and non-event entries. Check the two extremes against
   c421b7a5. Enumerate distinct design columns when no more than 1,024,
   refit #465's unit-ridge Cox model with nuisance slopes changing and
   report min and max HR. Otherwise retain conservative bounds only.
   Compare exact extrema to a second optimizer. Do not guess which
   arithmetic produced another contributor's result.
3. Independent conservative checks even if enumeration is possible.
   Profile the cue log HR at zero. There the two nuisance slopes are
   independent of the binary cue column. Bound the score at zero by
   allowing the changed entries to vary individually, maximizing it
   with ambiguous event entries on and other entries off. If the upper
   score is negative every fit points below one. At the full #465 HR
   (.781, rounded), maximize penalized log likelihood over the opposite
   extreme, turning on all ambiguous non-events and turning off any
   ambiguous event. At a negative coefficient this maximizes the
   conditional event probability separately in every risk set. If the
   resulting profile likelihood is below that at zero, concavity rules
   out an optimum at or below .781 for any mask. Require optimized
   gradients below 1e-6 and margins above 1e-5. These are numerical
   bounds on the penalized fit, not biological or sampling intervals.
4. Check that the far-cue design is reconstructed with exact ticks,
   that the OR agrees with direct endpoint counts, and that the
   unrestricted all-call fit reproduces #465. Do not vary labels outside
   the named uncertainties. Leave the overlap study to its proposer.
