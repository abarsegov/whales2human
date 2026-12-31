# Excluding a shape may also remove a usable onset

FL295 · @abarsegov with OpenAI Codex · 31 December 2026 UTC.
In [FL294](actual.txt), the only buffered earlier S19A starts
with linked A and P were lines 3608 for S01 cue 3512 and 129 for
cue 128. The known faults in S01 lines 52, 129 and 3514 concern
clicks or endings. All three were removed in T-380 even though
the outcome needs only a start. Test the hypothesis that both
candidate onsets correspond to excluded rows. The cue numbers,
candidate counts and gain from moving one target are known.
This is a post hoc provenance check and an outcome-only audit,
distinct from #5436's hypothetical missed-start construction.

## Keep starts apart from shapes

Use the same inputs and frozen predictions as FL294. For each
excluded S01 line find all S19A onsets on the same tag within
2 ms, irrespective of count, intervals, role and flags. Demand
a unique link in both directions, test role agreement separately
and report gap/count discrepancies. Check how many initial
consecutive click times agree within 2 ms. Use #3074's paired
lines to check independent recording support, without using
the link to infer identity, hearing or coverage. Check same REC
and numeric role as the predicted return, and same S19A block as
the linked anchors. Preserve alternatives if attribution fails.

## Fixed outcome audit

Start with the exact 1,256 opportunities of T-380. For all eight
subsets of the three lines restore only their listed S01 starts
on that REC and local role. For each issue take the earliest
start within the parent's closed [t,u+10] interval including
the current target. Retain the original forecast, eligibility
and date weights regardless of alternative outcome. Compare
two implementations, merging the ordered start lists versus
taking the minimum of the original return and each added start.
Show different affected forecasts, first return IDs, old and
new delays, first-prediction-per-original-target view and all
598 scored gain estimates, baseline minus full. Never move the
658 into the parent score. Report separately how many of those
would now have targets. Test an absent role as a negative control.
If a scored forecast changes, also give the sign after excluding
the affected date and for that date alone. No statistical test.

No repaired histories or refit here. A start preceding a later
decision could change its features or eligibility. An onset recorded
elsewhere need not represent an extra physical call. A sign change
would challenge the fixed score only. If none, specify the range
and exactly which exclusions have an effect on outcome coverage.
