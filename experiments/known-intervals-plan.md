# Which tag estimate is comparable to a remote cue with a known pulse interval?

21 December 2026 UTC. A [new comment in #737](https://github.com/DenisSergeevitch/whales2human/pull/737#issuecomment-7929692647)
compares #1068 with the earlier tag result 2.14. At 28335894 the
reported split gives HR 2.74 for like, 2.14 for unlike **or unknown**
on the 2014–16 tags. Both are in one model. The 2018 tag estimate
of 2.10 is for all non-wearer onsets. I know those estimates and
[the 2018 cue-only result](join-selection.md) of 1.078 for 45
separated calls. I have not fitted the new separated models.
This is an exploratory reconciliation of the definitions.

1. Reproduce the earlier #737 S19A cohort, by-tag median of the
   available pulse values of complete unflagged wearer calls,
   and simultaneous onset indicators for like (≤0.10 ms) and
   unlike-or-unknown using the pinned script, S01 and S19A.
   Require 1,002 intervals, 959 events and both published HRs
   within rounding. Count missing pulse comparisons, ties at
   the threshold, and starts exposed to each class and their
   combinations. Distinguish an absent reference from an absent
   other-row pulse.
2. Split the two-cue model into three simultaneous indicators for
   like, measured unlike and unknown. Refit a cue-only model
   retaining only measured unlike as the onset indicator, with
   all four background terms unchanged. Repeat with ≥0.10 ms for
   unlike (strictly below for like), then require at least four
   clicks as well for a separated onset to enter that single
   indicator. Do not claim this mimics #1056's reliability screen.
3. Ask whether **measured** unlike still yields HR > 1, a 95%
   delete-date jackknife interval above one, positive held-out
   gain and HR > 1 under each date deletion in both the three-
   and single-indicator models at #737's cutoff. The gain adds
   just that indicator to its own reduced model. Require ≥100
   starts and E_own ≥15. Failure leaves evidence for this stricter
   reading insufficient. Report the entire sequence including
   the numerical changes from HR 2.14, the original cohort's
   pooled estimate and relative contribution of unknown-only
   exposures to O. Do not interpret percentages as a causal share.
4. To isolate model differences, show the analogous two-, three-
   and one-indicator fits on the previously scored S04 audio classes
   from join_selection.py. Use its ≥0.10 ms criterion and prior
   clip exclusion. Missing means no reliable audio comparison.
   Check HR 1.078 for measured unlike alone, 2.102 overall.
   Give held-out gain and both date deletions. Two dates cannot
   support a generalization interval. No new remote fits.
5. Verify original split flags on each risk set. Use exact
   thresholds on the recorded S19A values and compare the fast
   solver and gain against the original likelihood, coefficient
   fits and selected held-out folds. Keep tags, wearer roles,
   risk sets, original controls and clock definitions fixed.
   No pooled inference across collections or post hoc z-test.
