# Does the 2–4 s rebound in #929 carry over to the #1056 remote recordings?

21 December 2026 UTC. Exploratory transfer with prior knowledge of
[#1056](https://github.com/DenisSergeevitch/whales2human/pull/1056)'s
0–2 s result, missed-group and duplicate sensitivities, and
[#929](https://github.com/DenisSergeevitch/whales2human/pull/929)'s tag
profile and example rivals. I have not scored this shape on S62R.
The remote pulse clusters are **inferred listeners**. Known mixing on
S04 means a result is about these assignments. It cannot establish
who clicked, or whether a particular animal postponed its start.

## Test

- Use #1056's exact 33 recording pairs, identities, activity clusters,
  unknown-start censoring, retained silences and encounter codes, with
  no new duplicate rule for the primary. Require its instrument gates,
  27 listeners, 192 events and 20 exposed starts under its single
  cue. Lock #1056 at a29dc3eb, #929 at fc060e9d and #465 at 82356744.
- Before any four-band fitting, report the rotation exposure floor for
  the new target using #929's 499 #465 rotations with full coda
  durations retained. The original timing question uses the latest
  other end in the listener's current pause, strictly later than the
  listener's previous end and no later than the candidate start.
  Bands [0,0.25], (0.25,2], (2,4] and (4,8] seconds. The floor is
  ≥100 events, and ≥40 mean rotated exposed starts **in each** of
  the second and third bands. Below any floor the transfer is
  inconclusive. Keep the descriptive fits and encounter uncertainty
  even then, omitting inferential rotation tails if below the floor.
- Use #929's four indicators and all five nuisance covariates, #465
  ridge and same-listener risk sets. Show all observed counts and
  fitted expectations with the four band coefficients set to zero,
  all hazard ratios (HR), and C = (O − E*) in (2,4] divided by
  (E* − O) in (0.25,2], undefined if the denominator is not positive.
  Verify bands against direct inequalities on every risk-set row,
  the event-only rotation counts against direct clock scans and the
  fitted expectations against uncompressed risk weights. Recover
  all nine coefficients via a separate penalized likelihood optimizer.
- A stable transfer requires adequate coverage, HR below one in
  (0.25,2] and above one in (2,4], one-sided refitted rotation tails
  ≤0.05 for both, C ≥0.5 and a 95% delete-one-encounter interval for
  C wholly above zero. Each deletion rebuilds all risk sets. If any
  denominator fails, that interval is undefined. Show HR intervals
  on the log scale transformed back. A missing predicted direction
  with adequate coverage fails the directional forecast. An unstable
  or imprecise estimate is inconclusive. Report the exposure gap
  before interpreting any fit.
- Challenge the result by dropping the two files with repeated rows
  (CETI23-037 and CETI23-224), dropping the putative 13 March group
  (CETI23-205, 213, 222 through 225 inclusive), and using #1056's
  stricter identity rule. Report descriptive HRs, counts and C even
  when underpowered. Do not present the inferred day as a verified
  date. No sensitivity can rescue the primary. No new cutoff search.
- Do not interpret C as a probability or evidence for a delayed
  reply. The tag results allow advance timing by a different whale,
  the recordings differ from the earlier tags, and missing short
  calls or conflated listeners can change both the cues and clocks.
