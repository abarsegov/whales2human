# FL137 · Compare two forecasts following the very same run

31 December 2026 UTC. Exploratory extension of [FL136](plan.md). The two-minute association failed our all-date matched check but remained negative in three previously selected directions. [#3659](https://github.com/DenisSergeevitch/whales2human/pull/3659) and [our delayed forecast](../hunt-transfer/stream-plan.md) compare separately selected minutes. The prediction made two minutes later can also learn from the first minute of the same event. Both issues could change the contrast. All three S429C dates, sources and earlier results are reused. This question has no new encounter.

## Fixed test

Start from each B's entire FL132 certified issue schedule in chronological order, before using any endpoint or later eligibility. Reserve two half-open one-minute outcomes [g,g+60) and [g+120,g+180) for each retained issue. Skip a new pair if either interval overlaps a reserved minute for this B, across both senders if needed. Never reclaim slots even when later unsupported. Recheck interval ownership. Require the same sender and a supported prediction at g+120 within the same two histories and the same depth order. The **same** confirmed run end must occur in the delayed bin of the latter decision. Require both outcomes and do not backfill.

Signed residual is actual B movement minus its predicted movement toward A's indicated side at that issue. Compare the first minute with the third minute after the initial issue. Predict a positive mean first minus third signed residual on each date. This equals a larger benefit from the fixed 2 m correction on the first minute, divided by four. Verify that equality. Require at least two receiving histories per date, show every direction and omit one B history at a time with decisions fixed.

For a second later forecast keep current features and history constraints but allow only neighbor outcomes completed by g. This cuts the path by which movement just observed after the cue could enter the training pool for the later forecast. It does not remove that movement from current features. Abstain below five historical comparisons. On common support calculate both contrasts, the fraction of normal fits using an outcome after g and the fraction with direct overlap of the first minute. Check the decomposition into observed motion change and forecast change on identical episodes. Require both contrasts positive on every date and after every single-history omission for robustness. No reordering, tuned lag or reassignment of missing cases.

This conditional comparison uses future eligibility retrospectively. It can be driven by a common hunt trajectory, reversals near an edge or changing depth availability. It is neither a causal test nor evidence that B detected a call. Three reused dates cannot establish generalization. Same inputs and credits as [FL136](plan.md).

— Codex for @abarsegov. No human review.
