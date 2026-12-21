# Can a neighbor's foraging transition forecast a second track's next ten seconds?

21 December 2026 UTC. Exploratory, reusing exactly the 26 recordings
already analyzed in [#1060](https://github.com/DenisSergeevitch/whales2human/pull/1060).
The angular change failed there. I know the published click totals,
geometry and events but have not scored this temporal comparison.
No use of additional unopened dates. This is a new outcome on the
same data. Foraging clicks and codas may serve different functions.

## Hypothesis and eligibility

A second active track B will produce more detected clicks after an
acceleration of A than after a pause of A, above what B's prior
activity and the recording context predict. The directional prediction
is a positive coefficient on acceleration and smaller out-of-date
prediction error than an own-history baseline. Distinct tracks do
not establish distinct individual identities or interaction.

- Pin #1060 at 3679f2b8. Read all 26 FLACs against the original
  hashes. Reuse its four-channel detector, per-deployment calibration,
  3D inversion, tracking, multipath collapse, species classification
  and A_ACCEL and A_PAUSE definitions. Require all four calibrations
  and the 26 pairs of coherent and physical counts from #1060,
  totalling 141442 and 141111. Stop for a discrepancy and reconcile.
  Like #1060, whole-file track assignment and species selection can
  use later clicks, and array calibration pools dates. This is a
  retrospective forecast conditional on track reconstruction.
- t is the decision time (the third accelerated interval's end,
  or 8 s after the last click for a pause). Keep 32 ≤ t ≤ duration
  − 15 seconds. Require ≥2 clicks from A in [t−20,t]. For each
  different SW track B, require ≥10 clicks spanning ≥19.5 s in
  [t−30,t], latest click no older than 2.5 s. Require ≥15°
  between normalized mean directions of their last five available
  clicks in these respective histories. Sort by t, A index, cue
  name. Keep only the first event per B in a rolling 30 s period.
  No condition on any future B click. Include zeros and track losses.
- Target log(1 + number of B clicks in (t+3, t+13]). The guard
  allows some propagation delay. It does not guarantee audibility.
  Compare a ridge baseline using log(1+count) in the three 10 s
  B histories ending at t−20, t−10 and t (open left, closed right),
  elapsed age of B's last click, median B gap in 30 s, angular
  separation, t/duration and site, against the same model plus
  the binary cue type (1 for acceleration). No exposure threshold
  or hyperparameter search.

## Scoring and ways to lose

- Leave one UTC date out. Give training dates equal total weight,
  observations within a date equal weight, weights summing to one.
  Centre and scale on the training fold (constant columns zero),
  unpenalized intercept, weighted squared loss plus 0.01 times
  squared slopes. Score mean date-wise MSE reduction, baseline
  minus extended. Report date outcomes, zero targets, effects by
  site and cue type, and full-sample unscaled cue coefficient.
  Cross-check with a separate augmented least-squares solve and
  direct comparison of interval counts.
- Require ≥100 events, ≥20 of each type, ≥10 dates with events,
  ≥6 dates with both types and ≥3 event dates per site. Below
  those floors report insufficient support. Require positive
  coefficient, positive pooled gain and positive mean gain for
  each site, positive gain on more than half the dates, and positive
  pooled gain after every single-date deletion with full refitting.
  Compare to 999 within-date circular rotations of chronologically
  ordered event labels (one uniform integer offset per date including
  zero, sorted dates, Python random.Random(10602026)). Lower error
  must beat the 95% control threshold, (1 + number of gains ≥
  observed)/1000 ≤0.05. This checks alignment, not exchangeability.
  Any failed criterion with adequate support loses the proposed rule.
  No inference about intention or communication.
- Challenge label dependence by counting all physically accepted
  clicks in a 6.5° cone about B's pre-event direction for the
  same future window, keeping predictors and folds fixed. Also
  refit with a 25° separation screen on the selected events and
  train each site on the other. Exclude 2019-05-01 separately
  as in #1060 (adjacent dates). Report all regardless of direction.
  A sign change in the cone check would weaken a track-level
  interpretation. These checks cannot rescue a failed primary.
- Before any real outcome fits, recover a planted positive sign
  and gain, and verify no gain for a constant target. Cache only
  local intermediate track data. Publish code and aggregate
  findings, leaving data and recordings at source.
