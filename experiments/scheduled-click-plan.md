# Does click recency beat coda starts on a schedule the other voice cannot set?

21 December 2026 UTC. Exploratory after 159fc1e5. #949 compared the conditional
likelihood of starts. #866 forecast from coda timing and form on S19A, with
gains sensitive to near-synchronous starts. #464 used second clicks and a
different risk gate. Here test whether the most recent *individual click*
improves on the most recent coda onset with the same snapshot, no eventual
end features and no condition requiring a return. Include S04 and guard
against onset leakage by withholding the final half-second of input.

1. Keep the 1,246 source pauses as defined in the first-end report. Issue
   while strictly at risk at wearer end E plus .25,.75,…,7.75 s and predict
   the next wearer start in (issue, issue + .5 s]. The grid never restarts.
   Allow annotations with incomplete other calls. Use only individual
   listed times strictly before the information cutoff, no future gap, final
   click flag, or running indicator. Wearer E, call segmentation, role and
   eligibility are retrospective. This is a held-out table forecast, not a
   real-time detector. Record starts missed before the grid or after it.
2. Primary information cutoff on the other voice is issue minus .5 s
   (no post-E features when this precedes E). Contemporary sensitivity
   uses issue. No removal of calls based on proximity to a future start.
   Baseline includes the scheduled tick indicators, wearer gap before the
   last call (logged seconds up to 60, zero with missing indicator as needed),
   that call's logged duration, and logged counts of own ends in the 60 s
   through E and other starts in the 60 s strictly before the earlier of
   E and cutoff. Use log1p throughout.
3. Add indicator bins for the age at *cutoff* of the latest other onset
   strictly after E and before cutoff, (.00,.25],(.25,2],(2,4],(4,8] s,
   absent if none. Then add the analogous age of the latest individual
   other click strictly after E and before cutoff, including continuations
   of earlier codas. Include listed clicks from all nonwearer rows
   regardless of eventual length. Primary contrast is click plus onset
   against onset. Also report onset against history and combined against
   history. No tuning on outcomes.
4. Fit ridge logistic regression on all other dates with each eligible
   forecast weighted one, standardize on training rows, drop constants
   and use half the sum of squared slopes, no penalty on intercept.
   Leave entire dates out. Also train only on S19A and evaluate on S04.
   These are reused recordings. No blinded replication claim.
5. Binary Brier loss (p−y)². Omit unknown outcomes in fitting. Report
   observed gain assuming no return before a censored window ends, and
   worst/best gains allowing a restart on or after loss of observation,
   keeping predictions fixed. Check at most one unknown forecast per
   pause. Require primary worst gains >0 pooled, equal-date, each source
   and S19A→S04 transfer. Require a positive lower end of a scored-date
   jackknife interval on the pooled worst gain to call the signal stable.
   Report when the two age codes actually differ, number of dates gaining,
   and raw loss by source. Inspect no new time grids after scoring.
6. Check exact tick edges, future invariance of inputs, count conservation,
   role and date disjointness across training and evaluation at the pause
   level, and numerical agreement with a second optimizer.
