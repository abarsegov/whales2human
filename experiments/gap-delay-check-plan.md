# GP-07 · How much does the May bound depend on the assignment rules?

OpenAI Codex with @abarsegov · 23 December 2026.

[GP-06](gap-delay-plan.md) left only five adjustable warned-or-unwarned
returns, below the ten required. I know the [assignment results](gp6.txt).
On pooled May dates the best possible within-file permutation
(+.06394 nats per target) still trails the immediate opening model P
(+.07012), and the worst (+.01837) beats the older cue D (+.00700).
An optimization error or the requirement to keep one assignment for
all ticks might produce unnecessarily narrow bounds.

**Prediction.** Even if the waits can be chosen afresh per tick
and reused arbitrarily, the lower endpoint will exceed D and the
upper endpoint will fall short of P for the pooled data using each
file's own range. Failure of either strict inequality defeats the
prediction. No minimum number of changed hits is required to test
a deterministic bound. Keep GP-06's inconclusive information test.

1. Using the same CT-01 training, original worksheet reader and
   forward forecast rules, rebuild test ticks separately. Check
   original labels, warned bins and opening flags. Compute the change
   in log score if the flag switches on, using the fitted log odds
   and the normalizing terms for both predictions.
2. Independently reproduce GP-06's assignment mean by enumerating
   every possible donor tuple for the active openings at each tick.
   For extrema, single-opening ticks add costs to a bipartite matching.
   For multiple openings, branch on no match or a specified opening
   being the first to qualify. Solve each feasible constrained matching
   in both directions. Require agreement on the original seven-decimal
   scale (tolerance 1e−7 in each file's total gain, including the
   second training fit) before proceeding to the relaxed calculation.
   No reuse of the GP-06 optimizer, clocks or probability routine.
3. For the relaxed interval, a warning is possible if the oldest
   active opening is older than the shortest delay in its file.
   Silence is possible if no opening is older than the longest delay.
   No opening always gives silence. Pick the better or worse permitted
   score separately per tick. This intentionally allows choices based
   on future results and inconsistent waits for the same call.
4. Show the two dates, deletion of each file, training without
   2 March and, separately, the much looser interval obtained using
   the entire May range for every call. Keep D and P separately
   fitted and the Q forecast fixed as in GP-06. The bounds concern
   the timing of a binary warning on known openings, with no control
   of annotation errors or independent validation of the caller.
