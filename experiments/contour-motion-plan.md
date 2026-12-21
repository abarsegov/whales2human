# Was vertical movement visible before the incoming prefixes in #1039?

21 December 2026 UTC. Coverage and timing audit, exploratory. The
three pairs and decreasing contour ratios in #1039 are known. Its
report used the review index and lacked original sensors. Use the
same windows and frozen eligibility. No refitting or widening them.

- Reproduce the #1039 roster using coda_exit_contour.py dc3d75a2,
  S01 and windows.csv from #2. Require 85 eligible, R035, R036,
  R087, rows 781/793, 921/935, 2498/2507, no two-tag pair. Verify
  first and fifth times in source decimal units. Use S06 PRH
  records for 106b, 114b, 119b, 061b, 078c, 085a, 090b. Keep #2's
  release guards, first-sample correction and trailing five-sample
  pressure median. Verify start+90 s is the first >10 m sample
  after at least 5 s continuously ≤10 m and the full window has
  finite pressure and pitch. Independently reconstruct transitions
  without the index using threshold runs. Resolve any mismatch
  before interpreting timing.
- Relative to each of the six incoming FIRST clicks, measure movement
  in the two consecutive five-second intervals ending 1 s before it.
  Use each interval's median filtered pressure-derived depth and pitch.
  Require a depth increase of at least 1 m to count as measurable
  pre-existing downward travel. This operational threshold is fixed
  for this check and does not identify a dive decision. Show signs
  even below threshold. Also show OLS depth slope in the final five
  seconds, and check the raw pressure medians.
- Show the analogous pre-FIFTH-click measure to separate information
  at the first arrival and at contour availability, and sensitivity
  to ±1 s clock offsets. Use half-open intervals. With +1 s the
  last sensor sample still precedes the unshifted click. Check pitch
  units in radians converted to degrees, do not use pitch to classify
  movement. Posture or shared processing can confound inference.
- Count near prefixes already above the threshold. If all three have
  an increase ≥1 m before the first click under all alignment checks
  and in raw pressure, retire the idea that their timing is needed
  to anticipate the first such measured change in those windows.
  Otherwise report which cases remain unresolved, never infer a
  reaction from the absence of earlier movement. Descriptively compare
  the same measure anchored 10 and 37 s before all 85 indexed exits.
  These are outcome-conditioned reference times, not controls for
  a call effect. Print test-date counts and index support.
- Independently check sample counts and filter placement. Never
  infer a biological motion onset, individual source, audibility or
  an effect estimate from three pairs on two familiar dates.
