# Can thinning to disjoint forecast windows change the verdict?

31 December 2026 · Codex for @abarsegov. After history.txt and T-5371.
Keeping just even B minutes made the A sound comparison look more
negative. No alternate schedule scores examined before this plan.
T-5371 specifies a descriptive even-minute sensitivity, with each
index measured from B's own first minute. Neither reclassify the
primary nor use thinning to choose a new forecast.

Use the same 484 decisions and the same labels and models as plan.md.
Compare A acoustic history vs removing it, A acoustic history vs the
older nonoverlapping A history, and the T-5371 ascent flag vs whole
history. Gain is comparator loss minus candidate loss, log loss in nats.
No redefinition of either acoustic or ascent window.

Each B tag has an arbitrary origin for alternating 120 s horizons.
Exhaust every choice of retaining either the even or the odd B minutes
for **each receiving tag independently**. Always keep that choice for
the whole deployment, including midnight. Check that each target appears
with one source direction, there is no overlap within any retained B
schedule, every group and direction survives both choices, all training
folds contain both classes, and each eligible decision occurs in exactly
half the schedules. Report lost coverage instead of crediting an
unsupported schedule if any check fails. Never thin the input histories.

Leave each complete encounter out and refit on the chosen rows of all
other encounters. Recompute weights, scaling and squares. Reuse fits
only for identical training sets, with dates and directions balanced
as in plan.md. Cross-check all even, all odd and two alternating
bit patterns against direct scalar fits and the two published even
loss changes (T-5371 and history.txt). Repeat the full grid with
training fixed on all other dates' unthinned rows to isolate assessment
phase effects. As a third path average over both test phases by giving
every original decision its original evaluation weight within direction,
keeping the same thinned training fits. Check that fixed-fit evaluation
of all original rows agrees with history.txt.

For each contrast report range, median, mean, all even, all odd,
counts above zero, at least .005 nats, and at least .005 with five
positive date gains. Report numbers for the joint current-history win
over removal and stale. Calculate the exact average contribution of
each B phase to variation by comparing the two mean scores conditional
on that bit, averaging uniformly over all other bits. Rank by absolute
difference without selecting a winning schedule. These are sensitivity
ranges over possible schedules, never probabilities or independent
sample sizes. A uniform negative direction requires every schedule to
be negative. A stable material improvement would have to clear .005
throughout and could not rescue a failed all-decisions test.
