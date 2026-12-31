# Can a weaker update or a steadier intercept rescue the forecast?

FL242 · 31 Dec 2026 UTC · @abarsegov with Codex. After FL241.
Nine of 14 dates improve but the average worsens by .02237623
squared clicks. Cold starts share the loss. The two practical knobs
below can vary continuously. Even an oracle using outcomes to pick
them might fail. Do not interpret a fitted optimum as validation.

Use exactly the 246 returns, folds and two training slope fits of
[FL241](plan.md), including all first targets. All earlier targets
were complete. For each model take its mean training residual c.
With m previous same-session residuals of mean h, set the intercept
to (m h + k c)/(m+k) for one common pseudo-count k in [0,infinity].
Use c whenever m=0 or k=infinity. This covers the observed rule k=0
and no local adaptation. Always give both models the same k.
Compare the own-only forecast B(k) with B(k) + a(F(k)-B(k)),
where F is the augmented fit, a in [0,1] is shared by all events.
At a=0 it is the same prediction. No sign reversal or extrapolation.
Preserve equal-date weighted squared error.

## Test and cross-check

Bound the maximum relative improvement over **all** (k,a) to 0.0001
absolute fraction or better. Use exact rational arithmetic for the
bound. For fixed k the gain is quadratic in a and can be optimized
analytically. Partition k using k/(1+k). Group by m so each block's
own error, linear and quadratic coefficients are quadratic in
k/(m+k). Enclose each with its endpoint and middle Bernstein
coefficients on each interval. Sum valid bounds and maximize the
quadratic upper envelope, checking that a lower bound on the baseline
is positive before dividing. Compare direct per-event predictions
at 0, 1, 10 and infinity with grouped scores and recover FL241.
Stop unresolved at 4096 intervals if necessary. Report endpoints
and one feasible near-optimal pair. If 1% is impossible, retire this
entire restricted update family for the present roster. If reachable,
test sensitivity to omitting individual dates at that pair only.
No extrapolation to stronger or other mechanisms. All choices follow
inspection of the same data. No nominal significance tests.
