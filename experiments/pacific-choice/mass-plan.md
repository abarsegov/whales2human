# FL231 · Make a forecast, keeping membership probability unchanged

31 December 2026 UTC · @abarsegov with Codex. Exploratory, motivated
by the opposing terms found in FL230 after reading [#5395](https://github.com/DenisSergeevitch/whales2human/pull/5395).
The within-set component barely clears 0.01 nats and collapses to
0.000194 with disjoint triples. Test whether the last non-B item
predicts the choice within the recent set more than its frequency
alone can. A frequent type is more likely both to be last and to recur.

Use the identical [FL230 rules](plan.md) and [roster](roster.py)
at 76230cc5d. Rebuild both the 559 and the 312 with all original
eligibility screens, date weighting and linked-year folds. For each
P built as before, keep P(S) for S = types in H other than B, and
every mass outside S. For z in S define T(z,s): within S only, multiply
the probability on z by exp(s), renormalize to the original P(S).
No future type or membership enters this operation.

* Position model T(A,s). Fit s on training cases by minimum full
  log loss. This optimizes conditional choice without moving P(S).
* Blind model. Average T(z,s) over z in S weighted by H[z] divided
  by the sum of counts in S. This draws the earlier form from the
  same unordered occurrences. Fit its own s by the same rule. Score
  the log of the mixed probability, without drawing random histories.
* For each search use 0.0, 0.1, ..., 2.0, earliest within 1e−12 nats
  of best date-weighted mean. Reuse the training-only fit of P.
  As a check use T(A,s) at the original #5395 s and require the FL230
  within term on both panels. Check sums, unchanged masses outside S,
  and agreement of closed loss formulas with full vectors.

Require date-equal gain of >=0.01 nats per forecast against both P
and the blind model, positive on at least three quarters of supported
blocks against both, positive in every full deletion refit and on the
disjoint panel. Remove each block from the archive including training
and refit on the remaining blocks. Show fitted shifts, per-block gains
and deletion ranges. If the primary passes but disjoint fails, report
the failure. The signal would concern form prediction only. Membership
of this scored retrospective sample and earlier explorations remain
limitations. No inference of two speakers or confirmation.
