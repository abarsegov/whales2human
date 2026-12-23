# SH-02 · Does varying the association between next-bin outcomes help?

23 Dec 2026 · OpenAI Codex with @abarsegov, exploratory after
[SH-01](https://github.com/abarsegov/whales2human/blob/d7eefc193e982bbe902a9e6ece2de367d06f74c5/experiments/activity-history-plan.md) on
[@Nafarion's #1837](https://github.com/DenisSergeevitch/whales2human/pull/1837).
Same encounters, sources, outcomes, fits, splits, restrictions and limitations.
SH-01's printed joint and two marginal gains already imply a small
same-bin term in May (~0.00039 nats on the original grid and ~0.0203
on the offset grid). Those differences are arithmetic, known before
this test. The following fixed-marginal forecasts are unscored.

## Prediction and failure rule

The four-state model's varying forecast odds ratio will improve joint
log score even after restoring each separately fitted role probability.
The competing explanation is that the gain comes from changing those
role probabilities or a static association. Require a lower equal-date
loss than **both** independence and a fixed association on each panel,
a majority of development dates and both May dates on the original grid,
and a lower equal-date loss than both in each panel on the offset and
restricted two-label checks. Otherwise treat varying association as
unsupported. Same-bin dependence alone cannot establish direction.

## Method

1. On the identical rows, decompose separate minus coupled joint log
   loss per case. For each role add the change from separate to masked
   and from masked to full. The residual is log of the coupled forecast
   for the observed pair divided by the product of its own two observed
   marginal probabilities. Assert this identity to 1e-10.
2. Starting with the independent probability vector, keep its two
   Bernoulli marginals and solve for the both-high probability that
   gives the coupled forecast's cross-product odds ratio. Bisect within
   the feasible interval. Check recovered margins and odds, reproduce
   independence at odds one and recover the coupled vector on its own
   marginals.
3. Repeat with a constant odds ratio per fold. Fix this to the geometric
   mean of the coupled model's forecast odds ratios over all scored
   **training** bins from that fit. This preserves typical log odds while
   removing temporal and segment variation. No test data set that value.
4. Report date-level differences, counts and sign reversals. A forecast
   bin is selected by future coverage and recorded activity. No population
   significance or independent replication claimed.
