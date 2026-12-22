# Is the loss without a repeat A just the cap on missing B?

22 December 2026 UTC · @abarsegov with Codex · follow-up dc98cd2a
after [28ad63f4](wearer-projection.md). I know that the update lost
about 50 ms vs B's unaltered clock among issues with no marked
same-role A return within 8 s. B also lacked a return in 29/92 and
12/23 of those issues. Use all of the same 435 and 109 histories,
dates, rules, timing limits and view ledger, fixed weights and
forecasts. No new data or refit. These are post-outcome diagnostics.

1. Within the A-absent subset, split the date-mean absolute error
   savings over B's clock into additive contributions for B marked
   by 8 s and B absent, assigning zero to the complementary group
   and retaining all original denominators. Check the identity
   against the original scores. If the marked contribution is
   negative on either panel, the mechanical penalty cannot fully
   account for that panel's loss. This decomposition does not
   impute the unmarked B outcomes.
2. Compare marked-B savings when A did and did not repeat, including
   counts changed, with the denominator restricted to each subgroup.
   Compare them within dates where both occur. Look for a later
   annotated onset of any role strictly beyond t+8 within the same
   REC as a crude way to exclude right edges. Repeat the no-A split
   there. Later marks are no guarantee of continuous observation.
   Flag fewer than four represented dates or fewer than ten changed
   forecasts as too thin to interpret slopes or transfer.
3. Separate A repeats strictly before the next B, at or after B,
   and absent in the window among B-marked cases. Preserve ties.
   Compare both with and without B returns carrying disputed credit.
   Keep all forecasts fixed and describe chronological order only
   on this tag clock. No use of these strata for advance predictions.
