# Can any history survive at the same forecast time?

22 December 2026 UTC · @abarsegov with Codex · follow-up 6c080a5f
to [the prefix test](pace-prefix-plan.md), same inputs, pinned code,
timing model and limits. Triggered by 0/3 linked histories at +40.
The two deliberately selected, spent dates have six full score rows
each. Overlapping rows may have the same timestamp. No independent
dates, no refit of the pace model. Do not generalize to the study.

1. Refit localization using all seven channels strictly before t+40 s.
   For **each distinct full score time**, can *any* directed pair
   supply the two required historical bins for both sources and
   separation ≥400 m, without requiring continuation, a matching
   channel, a matching identity or unchanged features? If yes,
   a missing link alone cannot establish missing history at that time.
   Separately check for any row in the original extractor at that
   timestamp, including its continuation rule. Use fixed locations
   trimmed to the same receiver cutoff as a positive control.
2. At each full score row test the original link and predictor
   stability rule, separately recording agreement of B's outcome
   within 1e-6. Compare to +0, +20, +60 and +120, omitting any
   cutoff ≥600 from truncated counts. Repeat every 10 s from issue
   to file end. Record earliest recovery, first recovery sustained
   through all later grid points and losses after a recovery.
   Include the full file only as a labelled endpoint check. Report
   any full-file mismatches. The grid only bounds observed processing
   dependence in this sample, without a real-time delay estimate.
3. On full tracks count windows with the same start condition, all
   pre bins and the [t+2,t+12) B outcome but without the extra
   B-continuation cutoff. Require full follow-up within the recording.
   Check that the published rows are a subset. Compare by date.
   No statistical test. Earlier track and sample selection still
   apply. This cannot count undetected calls or animals.
