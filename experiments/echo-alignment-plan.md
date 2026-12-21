# Does the CETI23-222 gap match behave like a delayed copy?

Exploratory measurement check, 21 December 2026 UTC. [Addendum E](https://github.com/lemonleks/whales2human/blob/0eb06dd2e171e1d354b34d6630138f58788f7471/experiments/remote-shortage-checks.md)
reports three repeated gaps with a 2.875 s delay for the 12-pick
candidate at 182.108 s. The insertion gain is −0.000400 with all
groups and +0.008789 excluding this one. We already know 9 and 4 of
its 12 picks respectively survive the individual #579 filters.
Neither the pulse comparison nor an interval match establishes an echo.

1. Rebuild the 25 candidates. Independently enumerate all contiguous
   three-gap matches with each gap agreeing within 2 ms and earlier
   source **onset** lag 10 ms–3 s. Require the reported match with
   row 84, identify which four picks and what proportion of each
   train is matched. Compare all other placements in that recording.
   Compute the fraction of the permissible onset clock covered by
   the union of matching row windows per candidate, then the
   probability of at least one match placing each of 25 independently
   and uniformly in its own file. Preserve each train's gaps and
   duration, not the exclusion mask or local activity. Repeat with
   the mask requiring the full candidate span to stay outside all
   annotated spans ±50 ms, as required by C2. Intersect each
   eligible clock with [0, duration minus train length]. These are
   descriptive opportunity calculations, not exchangeable nulls.
2. Test a simple attenuated delayed copy of the matched quartet
   with constant lag, shared polarity or inversion. Use #1056's
   bandpass and its direct-peak rule (−2 to +4 ms) on each click.
   Require spread of the four re-centred delays ≤0.2 ms and a
   common delay giving signed normalized waveform correlation
   ≥0.5 for **every** click. Search ±8 ms around the first
   matched annotation lag in one-sample steps. Correlate the
   source window from 0.25 ms before the peak to 5.25 ms after,
   de-mean and normalize each window. Also show best correlations
   allowing separate delays within ±2 ms of each re-centred
   lag, including independent sign flips, as a relaxation.
3. Verify the common-delay scorer with positive and inverted
   synthetic copies at known lag and a control with one pulse
   displaced by 1 ms. Require recovery for the exact copies.
   If either common-delay condition fails, the simple-copy
   account lacks support. If both hold, report compatibility
   only. Noise, reflections, motion, masking, band filtering
   and source attribution remain open. No new timing refits.
