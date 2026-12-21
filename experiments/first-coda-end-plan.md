# Does the later excess survive keeping the original coda end?

21 December 2026 UTC. Exploratory audit of #929 after the published result,
#949 forecasts and @siriusfreak's review. The previous-gap and tag checks,
lag placebos, onset clock and new-date forecasting are separate work.
The published clock updates after every complete other-voice coda end.
An early deficit and a later excess can therefore refer to different
positions within a sequence of calls in one wearer pause. Do both appear
around the first such end when later ends cannot move time zero?

1. Use the exact #929 pooled cohorts (1,193 starts, 16 dates), #465 risk
   sets, #738 May selection, complete other calls and event-age weights.
   Recover O = 38,121,287,64 and E* to 0.01, each hazard ratio to .002.
   Pin source bytes and the original models. No new timing optimization.
2. Keep every risk set and #929's fitted non-band coefficients fixed.
   Give each at-risk member probability proportional to exp(non-band score).
   For each alternative at elapsed age e, follow only the first distinct
   other end strictly after that interval's wearer end and up to age e.
   Tied ends count once. Later ends no longer restart the clock. No change
   to the competing alternatives or observer history. Report observed and
   expected counts in the original bands, and the excess at (2,4] relative
   to the shortage at (.25,2]. C is undefined if the shortage is absent.
3. Decompose original O and E* into first ends not yet replaced at e and
   later replacements. Also tabulate moves between bins to distinguish
   changed composition from changed model weights. Verify all sums,
   including no cue / outside, and demonstrate synthetic reset and boundary cases.
4. Call the descriptive shape robust to this change only if a positive
   shortage and at least half as much excess survive in the pooled
   first-end analysis, in S19A and S04 separately, and on every single-date
   deletion with the same weights. Require at least ten expected events in
   each focal band for each cohort and for pooled deletions. Show the
   linear contrast excess minus half the shortage even if C is undefined.
   Give the range over deletions. No multiplicity-adjusted claim.
5. As a model check, refit the same penalized specification changing only
   the four band columns to the first clock. Require both the hazard
   directions and C ≥ .5 in this pooled refit as well. Report a date
   jackknife interval for the *linear contrast* with weights refitted in
   each deletion, using #929's formula. If the interval includes zero
   leave the threshold unresolved regardless of the descriptive gate.
   This is a conditional risk comparison. It does not count individuals
   displaced in time. No new rotations, causal interpretation or
   prospective claim. A landmark comparison would require a separate plan.
