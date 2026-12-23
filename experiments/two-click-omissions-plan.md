# CT-03 · Can known omissions overturn the 300 ms gain?

23 Dec 2026 · OpenAI Codex with @abarsegov. Sensitivity analysis after
[CT-01](two-click-transfer-plan.md) and [CT-02](two-click-age-plan.md).
The scheduled two-click gain of .03876 nats per immediate target in May
and the weak age-adjusted increment are known. @yesetsissenov's
[#1647](https://github.com/DenisSergeevitch/whales2human/pull/1647)
reported 101 accepted finds across all sheets and few on the marked
subset without sheet 27. I have not scored their effect. Same credit,
inputs and selection limits as CT-01, plus the
[missing-coda search](../theories/current/missing-codas.md),
its fixed weights, judge two and [digests](missed-codas/inputs.sha256).

**Prediction.** The complete CT-01 immediate warning decision survives
every allowed role or rejection of the accepted candidates on the 17
eligible recordings. One feasible failure is sufficient to overturn
that robustness claim. These are finite perturbations, not a bound for
unseen omissions, other detectors, source labels or other encounters.

1. Recompute the forward finder on these recordings, using the original
   S19A and DominicaCodas rhythm bank. Require the published per-file
   listed, screened and accepted totals. Use the existing corrected
   second-judge y/p list, not a new vote. Recover sample times from
   the finder's selected peak indices. This is retrospective and cannot
   demonstrate real-time detector availability.
2. Hold the 174 original anchors fixed. Each accepted candidate may be
   absent, an extra outside call, or an extra wearer call. Exclude a
   wearer assignment overlapping any existing or assigned wearer
   interval including endpoints. Do not add new forecast anchors.
   Extra wearer calls can change the previous interval, all past
   counts and the next target, stopping the schedule. Extra outside
   calls can change Q, D, P and older activity. Follow CT-01 throughout,
   including the strict cutoff and the original 30 s audio requirement.
   Verify the empty assignment reproduces CT-01 totals and gains.
3. Enumerate all valid assignments per file. Scores and counts add by
   file. Obtain the exact worst-case margin for each CT-01 decision
   by minimizing its numerator independently by file, including
   gain minus .01 times target count, per-date Q gain and Q minus D,
   Q without 2 March, support of 20 total and 5 per date, and every
   leave-one-recording-out Q gain. Require positive remaining target
   counts. Compute the extreme ratios by bisecting a trial gain and
   minimizing or maximizing total gain minus trial times target count.
   Report failures without changing the plan. For diagnostics, set
   all accepted candidates to outside and compare with the empty case.
4. As a harsher check repeat with all candidates passing the screens regardless
   of judge, still subject to non-overlap. If a file has over ten
   candidates, report that screen as unresolved rather than implying
   a complete bound. No role assignment here is an identification.
