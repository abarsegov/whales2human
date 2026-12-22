# Other voices after a wearer coda · measurement stress test

22 December 2026 UTC · @abarsegov with Codex · exploratory follow-up
to [#1083](https://github.com/DenisSergeevitch/whales2human/pull/1083).
Known before this test: 93 observed, 140.37 expected, HR .632637,
upper date limit 1.019968, 523/957 starts on March 2. Known pulse
differences from our S07 replay of [#748](https://github.com/DenisSergeevitch/whales2human/pull/748).
No reserved sample. The parent remains inconclusive.

- Freeze #1083 d1a5d2f9 and #548 ac71332f. Verify input checksums and
  #548 anchors, and reproduce the primary counts, predicted count,
  HR, jackknife limits and held-out end-cue gain of #1083.
- Test whether the mapped discrepancies alone could change which side
  of one the upper limit falls on. Primary: replace non-wearer worksheet
  medians on sw061b by S07 values where the absolute discrepancy exceeds
  .25 ms (29). Compare all 59 confident pairs, all 99 paired medians,
  and excluding those 99 calls from listener eligibility. Keep every
  other input including wearer signatures, times, duplicate flags,
  voice labels and activity clusters. Reapply the >.10 ms requirement,
  rebuild the listener intervals, competitors and covariates each time.
- Report far-class changes both ways, exposure and event counts, HR,
  95% date jackknife limits, leave-whole-date-out gain and March 2
  held-out gain. Cross-check original and primary estimates with a
  separate score solver. Check all other date designs remain unchanged.
  Repeat table and all paired fits with #1083's competing unknown
  starts censoring rule.
- A changed upper-limit decision must recur on the confident and all
  paired substitutions for a stable threshold change. Check a sign
  reversal or nonpositive held-out gain separately. Also check every
  single switch from the worksheet and every single reversion from
  the fully substituted set. Report ranges of point HR and upper limit
  over those two sets, without choosing individual rows to repair.
  This will not bound combinations of several simultaneous errors.
- No new verdict, rotations or re-selection on these data. Audio
  estimates can err too. The mapped excerpt is one part of one tag
  and the caller labels are assumed. No general correction, individual
  sound estimates or source data will be published.
