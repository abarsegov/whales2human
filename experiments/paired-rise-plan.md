# Does a pause on one tag warn of upward motion on the other?

22 December 2026 UTC · @abarsegov with Codex · exploratory, reused
dates. [#472](https://github.com/DenisSergeevitch/whales2human/pull/472)
tested a change of pace against vertical travel. [#784](https://github.com/DenisSergeevitch/whales2human/pull/784)
tested projection errors. [#362](https://github.com/DenisSergeevitch/whales2human/pull/362)
tested codas before rises. Here the signal is a gap in detected regular
clicking on a second tag. A shared dive transition could help forecast
movement even without communication.

## Before looking at future pressure

- Use S429C clall.txt and S06 v2 10 Hz pressure. Check SHA-256. Use
  #429's measured links on Dominica dates with both pressure records.
  119ab, 061bc if both files can be verified, 078ab and pre-break ac
  and bc only, 090ab and 091ab. Read A to B in both directions.
  Map 091a click time to pressure by subtracting 11.23 s after
  the skip, exclude windows touching it. End all 078c windows before
  16346.25 s. Respect #429's suspected release cuts with 30 s margin.
  Unknown attachment, incomplete clicks and one-time offsets remain
  limitations. Never require a subsequent click to qualify.
- Every 30 s on **B's local click clock**, require both records from
  t−120 to t+60. Use one-second trailing medians, pressure increasing
  down. Require both depths ≥100 m, at least one sequence of six
  consecutive marks with each gap in [.25,1.5] s on A in (t−45,t−15]
  and on B in (t−15,t]. Exclude a possible shared train if either
  history in (t−45,t] matches the other at ≥5 distinct marks per
  side in a 4 ms wide delay band within ±3 s. Check without that
  screen too. Define a pause as **zero** marked clicks on A in
  (t−15,t]. Some rapid feeding clicks may be omitted by the source.
- Before outcome scoring require at least three dates each with
  ≥5 distinct paused origins ≥60 s apart (pool directions on one
  date clock, earliest first) and ≥20 nonpaused B origins. If that
  fails stop at the support result. Report all dates, including
  zeros, without choosing pairs on the outcome.

## Score if supported

- Predict B's net rise in metres from t to t+60. Exclude missing
  pressure, never censor changes of activity. Keep dates passing
  the support rule. Average over A choices for each B origin by
  weighting their losses equally within it, then give each date
  equal weight. Hold out one whole date in turn, including all
  partners. Compare a ridge regression with the same regression
  plus the binary pause indicator. Standardize with training data
  alone, weighted mean squared loss plus .01 times squared slopes,
  unpenalized intercept. Fit the new slope without a sign constraint.
- History has each tag's depth now and rise over 15, 60 and 120 s,
  absolute depth separation, each tag's count in (t−45,t−15] and
  (t−90,t−45], B's last 15 s count, and median regular-range
  gaps in the two required train windows. Compare to adding a stale
  pause indicator on A (t−120,t−105] instead. Verify ridge solutions
  by augmented least squares and pressure indexing independently.
- Require an equal-date MSE saving of ≥1% against history, better
  than stale, positive gains on a majority of dates, and positive
  pause coefficients on every training fold. Challenge any gain
  by removing each date and refitting, by using the 15 s grid offset,
  dropping the shared screen, shifting A's entire history ±2 s and
  restricting to B not already rising >10 m over 30 s. Show results
  on common supported dates, flag any loss of support. A sign reversal
  on a check makes a gain unstable. No claim of audibility or causal
  response, and no independent confirmation on these repeatedly
  explored encounters.
