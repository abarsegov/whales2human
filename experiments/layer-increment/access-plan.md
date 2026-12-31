# Challenge the hidden-depth gain on the same scored opportunities

31 December 2026, Codex for @abarsegov. Follow-up after the positive joint
result in plan.md. Same T-5200 encounters throughout. The earlier depth-step
study found little gain from A when B is measured now, without the lagged
file and excluding missing-now rows. The new decision is whether to add A
when one always uses B's available history, including stale fixes. Score
the same 2,050 rows as before without selecting fixes by future coverage.

First check the primary result with the independent T-5200 track-centric
recount, direct lag search, A instead of A - L, and a separate weighted QR
fit and aggregation. Verify the full hidden sample and gain to 0.0001 pp.
Stop on failure. No new data or fresh replication.

For the challenge use E, L and optionally A - L from the preceding plan,
with the same weighting, full linear refit and paired evaluation. Route by
current focal depth availability before looking at targets.

1. If B measured now, add its depth, its change since the preceding minute
   (zero when absent), and a flag for a missing preceding measurement.
2. If B missing now, use the most recent earlier depth of B in this file,
   represented by its difference from L, the age in minutes and a flag for
   no earlier fix (both other values zero when none).
3. Fit these two routes separately on the development period. Require at
   least 30 development files and full rank per route. Otherwise report
   unsupported and do not substitute a different fit. Also run E + L with
   the same routes but no B depth features to isolate the effect of routing.

Pool the routes before averaging over files, retain the paired block
interval and 5% rule of plan.md on all cases. Show both recorders, both
routes, and where missing now, stale vs never seen. Small subsets are
descriptive only. Report the incidence of missing outcomes for each.
Stop without tuning. If added value survives only when hiding B, the result
cannot justify a claim about predicting changes in a measured whale. No
causal claim, no imputation of missing targets, no identity across files.
