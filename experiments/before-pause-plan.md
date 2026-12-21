# Does the wearer's prior movement account for the timing gain?

21 December 2026 UTC. Exploratory follow-up on the S19A portion of
007062a2 and 159fc1e5. The other call could occur when the wearer's
movement already predicts a return. #760 measured change immediately
before a return. Measure here before the *preceding wearer coda begins*,
so a future restart cannot set the sampling time. No new response grid.

## Fixed sample and motion

- Recreate the same 497 anchors and 7,091 control uses from #929's
  1,246 pauses, then keep S19A only (417 anchors). S04 has no S06
  traces for this test. Use only the previously defined exact-age,
  same-tag, same-cluster comparisons. Keep a whole matched set or
  discard it if any member lacks motion. Require 300 anchors on 8 dates
  and 100 anchors without the largest date, else report inconclusive.
- Jacobs et al. S06 v2 with archive SHA-256 checks. Use each S19A
  tag's own elapsed time, not the shifted S01 annotations. End the
  10 s motion window two seconds before the beginning T of the wearer
  coda whose end E starts the pause. Use [T−12,T−2) exactly at file
  rate, index zero at t=0. No interpolation. Require finite p, pitch,
  roll and three-axis A, full coverage, fs of 10 or 12.5 Hz. Following
  #760, trim each last minute and stop 30 s before its release times
  where given. Keep still intervals. Do not infer attachment or exact
  timing from this. Record any overlap of an anchoring call's start with
  or before the end of the motion window.
- Eight features. Mean depth, signed and absolute least-squares depth
  slope against seconds, mean sine of pitch, mean cosine of roll, RMS
  3-axis acceleration change per second between successive samples
  logged with log1p, then RMS wrapped pitch and roll changes per second
  logged with log1p. No later sensor samples. Sensitivity moves the
  entire window 10 s earlier, comparing on its own complete cases.
  Filtering, clock errors and acoustic labels may still bias results.

## Outcomes

- Reuse the three-category prediction and leave-date-out regression of
  159fc1e5, with comparison weights and censor bounds unchanged. At
  T's subsequent first other end + .25 s forecast a wearer start by 2 s,
  from 2 through 4 s, or neither. Refit on the S19A matched sample.
  For the same cases compare history H, H plus the end marker HE,
  H plus prior movement HM, and both HME. Primary is the gain HM−HME
  in loss, compared with H−HE. Report HM vs H and HME vs HE as well.
- A measured movement explanation needs positive H−HE, improved HM over
  H, and HM−HME at most half H−HE, on the pooled score, equally
  weighted dates and after excluding the most represented date and
  refitting. Require the same signs under the shared censor completion
  bounds for each *linear contrast*, not separate extremes subtracted.
  Give scored-date jackknife intervals on observed pooled HM−HME and
  half H−HE minus HM−HME. Do not claim mediation. Where H−HE already
  fails there is no stable gain to explain.
- Diagnostic of selection. Can earlier movement tell which pause will
  carry the end marker within the retrospective matched sets? Logistic
  ridge (same training-weight scaling, unpenalized intercept, unit penalty)
  on the first seven older H features with and without motion, holding
  out dates. Binary squared-error change, pooled and equally weighted.
  No current coda covariates. A positive change indicates imbalance,
  not a usable prospective alert. Also report the three-class results
  restricted to first ends belonging to codas begun strictly after E.
- No tuning. Verify the published original roster, hash and sensor
  bounds, analytic synthetic trajectory and timing edges, role weights,
  train/test separation, probability and score identities, solver
  agreement and complete censor accounting. Report limitations including
  overlap, repeated comparisons and noise in other-voice labels.
