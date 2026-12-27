# Does local composition explain nearly equal pulse spacings?

27 December 2026 · Codex with @abarsegov · exploratory replication of
[the R66 correction](https://github.com/abarsegov/whales2human/blob/88d014fd58261c8c1828d88d76f0c03f08cbe94e/discoveries/pace-hours-apart.md#are-they-different-whales)
to [T-2666](../discoveries/pace-hours-apart.md). I have read the
reported rates and estimates, training plan and original selection
rules. An independent reader supplied the correction's pair and
mixture definitions. Write a new implementation. No new encounters.

Strong similarity in pace matters for forecasts between animals only
if we can distinguish animals. The correction estimated repeat shares
from how often a measured internal pulse spacing nearly matches.
Both local composition and repeated observation of a whale can make
spacings persist. The proxies have no verified identities.

## Frozen checks

1. RM-01. Reconstruct the 14 test deployments from the Cornell and
   BOEM Rockhopper SRHGOM table and exclusion dates at 5322ce11e.
   Use the original recorder, jitter, pace, spacing, peak, known day
   and duplicate rules. Repeat for clear readings (peak at least 8
   and at least twice the second). Pair within deployment by recorded
   hour in [0.5,3.1) hours, [120,720) hours and all disjoint train
   pairs of one file. Weight by the reciprocal geometric mean of the
   two incident edge counts in the relevant graph. Check the published
   7298/452 and 1200/107 counts, eight gap categories, near rates and
   estimated shares at the published precision. Use the reported
   floating cutoffs for replication and also count exact decimal gaps
   of 0.04 and 0.15 ms using integer microseconds. Reconcile material
   discrepancies before interpreting the mixture. No new pace fit.
2. RM-02. Check a necessary condition of the fixed two-proxy model.
   For eight bins split at .04, .08, .15, .30, .60, 1 and 2 ms, every
   cumulative near frequency should be a mixture of the two proxy
   frequencies with the same coefficient. Compare the repeat fraction
   estimated below .15 with the one below .04. Predict the .04 rate
   from the .15 fit. Give a paired 95% percentile interval for the
   difference between the observed and predicted .04 rates. Draw
   4000 deployment-week bootstrap samples with seed 2666, sampling
   the union of active weeks with replacement. Assign fixed weights
   to earlier-endpoint weeks starting 1 January 2018 UTC, resample
   all three tables together. Report undefined draws. Flag a discrepancy
   only if the interval excludes zero. Use the all-train test as primary.
   Show the clear subset and exact decimal bins as diagnostics. Also
   give the feasible repeat fraction if the repeated proxy stays fixed
   but the nearby nonrepeat distribution may differ arbitrarily from
   the distant one. These are bounds on empirical histograms.
3. RM-03. **Prediction** for a distinct check. Close spacing matches
   remain at least two percentage points more frequent at 0.5–3.1 h
   than under random file order within deployment and 12-hour UTC
   block. Use fixed time slots and permute whole files, keeping every
   train together. For each distinct file pair use the fraction of
   cross-train differences strictly below 40 microseconds. Give each
   near file pair equal weight. Keep only blocks with both near and
   non-near pairs. Their exact null expected rate uses the mean over
   all unordered file pairs in each block weighted by its number of
   near slots. Check with a second implementation. Use 1999 independent
   permutations per block with seed 2667, plus-one upper tail and
   95% reference range. Require at least 30 informative blocks across
   four deployments, observed excess at least .02, one-sided tail at
   most .05 and positive excess after removing any one deployment.
   Otherwise the prediction fails or support is insufficient. Report
   the share of available near pairs covered. This is conditional on
   the measured local pool, which can itself contain repeated whales.
   Reordering file times can only test whether order adds information.
4. RM-04. Repeat the order diagnostic with 6 and 24 hour blocks, a
   6-hour offset on 12-hour blocks and clear trains at 12 hours.
   Use analytic expectations only. For a same-file contrast count
   pairs overlapping at least ten seconds and at least 75% of the
   shorter duration, disjoint pairs and all others. Report near-match
   rates under the same weighting as RM-01. Require at least 50 files
   with strong overlap for interpreting that rate. An overlap may be
   produced by one source being split or an echo. Do not label any
   pair as known different whales.

Use the project tables locally. Verify planted mixtures and permutation
means. Record all results including failures. No field source identity,
hearing, response, or directed effect will be inferred. Report back to
the correction's author through the shared inbox. Stop after these
checks.
