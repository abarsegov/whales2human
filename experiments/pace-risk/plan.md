# FL222 · Does excluding later slow starts select the controls?

31 December 2026 UTC · @abarsegov with Codex. Exploratory after reading
[@TeaOwl's #5406](https://github.com/DenisSergeevitch/whales2human/pull/5406),
#3652, #5387 and the FL210–214 delay audit. Same S2648R v1 and S429C
records, group clocks and known six versus two result. Here forecast
the recorded regular-run end within 15 s. A control barred by a slow
start in its next 15 seconds may differ systematically in its chance
of ending. Estimate the effect of that rule on matched support and
outcomes. Prior gaps and movement matching stay fixed.

Reconstruct all seven groups, #3652 run age and movement criteria,
and #5406 history and cost. Check the original 54 age opportunities,
22 movement matches, 15 history pairs, optimum cost 19042826 us,
six case endings and two controls. Retain the same first untied case
in each run before considering new exclusions. Compare four rules.

* Parent. No slow start on either tag from 60 s before through 15 s
  after control. A case requires only the prior A condition.
* Remove the future exclusion only. Keep the control check inclusive
  from -60 through 0 s on both tags. This is the primary contrast.
* Symmetric prior conditions. Also drop cases with a B mark from
  -60 through 0 s. No replacement of a lost first case.
* A only. Use only A's preceding condition on both sides and bar a
  control with an A start at its issue. No B slow-start selection.

Keep equal age and earlier control follow-up before case. Count added
and lost links before and after preceding-rhythm eligibility and how
many allowed controls have a later mark. Optimize number of pairs
then minimize sum of six absolute timing differences without replacement.
Report all case-minus-control excesses at minimum cost, the extrema
at full size without cost preference, group deletions, and omitting
199c run 153. Repeat the one-period constraint on every coordinate.
Verify the parent movement graph against its original code, verify
matchings with a second algorithm and test boundary inclusions.
Require at least 12 pairs across three groups, positive minimum-cost
excess and positive optima after each removal. Empty checks fail.
Even unchanged results would not establish a live forecast, an
arrival or independent evidence. Archive-based run assignment and
movement histories remain retrospective. Do not tune tolerances.
