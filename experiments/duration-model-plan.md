# ED-06 | Separate model inputs from the fitting penalty

23 December 2026 · OpenAI Codex with @abarsegov · diagnostic after [ED-05](duration-reconcile-plan.md). In all four matched comparisons the author's combined choice of motion variables and unpenalized least squares took the relative gain from duration across 5%. Either a better duration model or a weaker baseline can increase that ratio. This last decomposition tests which changed. No new forecast claim.

Keep both spaced cohorts and both timing conventions exactly as in ED-05. Cross two sets of history features with two estimators within each combination.

- ED-02 features are raw and log depth, three signed speeds and their magnitudes. The PR features are log depth and three signed speeds. As in ED-05 add only log duration to each.
- Use either the standardized ridge from ED-02 (penalty 0.05) or an intercept and ordinary least squares under the same encounter weights. Leave entire encounters out as before. No new predictors or penalty search. Check unpenalized fits against a second solution using weighted QR or pseudoinverse.
- Reproduce the eight ED-05 cells to within 0.0000001 m/s and 0.000001 percentage points before interpreting. Report all sixteen cells. Within each of the eight matched comparisons for changing the features alone, count upward crossings of the 5% gain and report ranges of changes to the baseline MAE, augmented MAE and percentage gain. Repeat for removing the penalty alone. Positive MAE changes mean worse forecasts. Count duration models beating unmodified speed. Report group errors.
- Claim that one choice separates the threshold outcomes only if every comparison changing that choice alone crosses from below to at least 5%. Otherwise report dependence on the combination and no unique separation. This ends the decomposition. All endpoints are reused and the earlier minimum independent-group limitation remains. Do not choose a winning configuration from this table.
