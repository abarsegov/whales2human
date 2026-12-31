# FL220 · Does it have to be this series?

31 December 2026 UTC · @abarsegov with Codex. FL219 saw a contour
increment on S01 after adjusting for both earlier counts. Adjustment
for duration and timing attenuated it. T-2434 used related dates and
a future control, and T-2441 failed transfer. Here compare two observed
series of the same local role and count, both completed in the past.

Use the FL218 screen. For each P,O,T take H, the last completed
series of O's local role ending strictly before P starts, within 30 s
of that start and with the same click count as O. Require the same REC.
Choose by end then line. Reject if that H is a linked view or affected
ending (same FL218 rules). Keep the rest of the parent ordering.
Condition on these matched cases. Show strict as a sensitivity. The
forecast is at the first listed click of T. Changing roles, unobserved
series and detection bias can violate the intended interpretation.

First fit each #4998 pair of models on the full screened training dates.
Hold those coefficients fixed on the matched test events. Score the
P-only prediction, P+O and the same P+O model replacing only the
outside slope by H's. Also compare two models refit on matched training
dates only. Add O slope to P slope, both counts and the FL219 timing
controls plus log duration of H, log(1+gap from H end to P start)
and H slope. Reverse the inclusion of the two slopes to measure the
older increment. Always hold out the entire date prefix. Verify paired
errors from the difference of squares. Report separate results by
whether T has role 1. Compare with greedy disjoint test quadruples in
chronological order within REC, keeping all training untouched.

For a local lead require at least 60 comparisons across six dates.
Require the current contour to improve by >=1% pooled over both
P-only and the frozen older replacement, positive equal-date changes,
and positive improvement over the replacement with each test date
removed. Its refitted increment over H and timing must reach 1%,
exceed the reverse increment and improve equal-date error. Require
positive replacement advantage in both role directions, on disjoint
quadruples and on the strict subset. Empty checks fail. A positive
result would still need new independent sources. No stronger causal
interpretation, identity assumption or tuning after scoring.
