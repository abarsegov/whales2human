# Why does 3 May 2020 change the sign of the rate forecast?

Exploratory diagnosis of [the failed rule](adeon-rate-plan.md).
I know that 3 May has 8 events with mean gain −0.20344 and that
omitting this date and refitting changes mean gain from −0.01881
to +0.00574, the only sign change among 16 date deletions. This
post hoc work cannot rescue the primary rule.

1. Rebuild all primary folds. Separately drop each date only from
   the reported average, keeping predictions fixed, and drop the
   same date from training too. Decompose the change into the
   contribution of that date as a test and the impact on fits for
   all remaining dates. Test the specific explanation that the
   direct test error alone is enough for the sign reversal.
2. Print the eight observed rows on 3 May with inferred A and B
   indices, cue, B count, separation, errors and gain. Group by
   source transition and B to reveal repeated use of the same
   cue or track. Remove one local track at a time in either role
   on that date, then one distinct cue at a time. Refit without
   admitting later replacements to the refractory set. Show the
   range and name sign reversals. These diagnostics condition on
   the original 251 selected cases.
3. For all dates, give each distinct A transition equal weight
   within date on the existing held-out predictions. Also give
   every event equal weight across all dates, and restrict to
   dates with ≥5 and ≥10 opportunities as suggested by #1060's
   support discussion. For the last two thresholds, compare an
   evaluation-only restriction and complete refitting. Keep
   training date-balanced. No p-values. If a sign change requires
   dropping data, document that dependency and keep the original
   verdict.
