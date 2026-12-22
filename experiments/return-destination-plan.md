# b47409d1 · Which count replaces the returning role's previous count?

Frozen 2026-12-22 before destination scoring. Exploratory, selected after #1111 (type changes), #896 (unconditional count), #1170 (persistence) and many other project tests on reused recordings. A small amount of exact copying could help even if predicting a change is hard. Test one rule, with no weight search.

## Sample and timing

Use [#1170 at 645c3e67](https://github.com/embriodead/whales2human/tree/645c3e675d78cf2263913d6c4d83fee1f04ab882/experiments), its return_count.py, return_identity.py and return_identity_transfer.py, and its audience-identity.sha256 and inputs.sha256. Use their unmodified events, counts and four panels, including the original worksheets. Require the published denominators and short/long repeat counts in every panel. No concatenating files. B, previous B (P) and intervening A denote annotated local roles. Use the latest eligible A ending ≥250 ms before B onset. The opportunity is given at B onset, before revealing B's count. No prediction that B returns or that the turn was addressed to B.

## Frozen distribution

Fit only on the seven early EC1 dates, always excluding the test date. Score early EC1 as development, later EC1 and both May S04 dates as transfer, single EC2 date as descriptive. Reuse the unadjusted no-A repeat probability from #1170, add-one within P count equals five × P repeated its own preceding count (its streak rule). Fix this probability across forecasts. For any previous count p, assign the remaining mass over k ≠ p as follows.

1. Take the empirical destination counts across all training changes, plus five observations from g(k) = 0.2 × 0.8^(k−1), k ≥ 1. Remove bin p and renormalize.
2. Take the empirical destination counts among training changes out of p, plus ten observations from step 1 and normalize. This is the own-history comparator.
3. If A count differs from p, mix 90% step 2 and 10% point mass on A count. Otherwise use step 2 unchanged. No test outcomes enter either forecast.

Score log2 probability ratio of step 3 over step 2, positive favors A. The full normalized forecast scores every return, including zero gain on repeats. Also show bits/change, exact matches and the number of changes where copying is possible. Check normalization with analytic tail and verify the two gain calculations agree. Show date totals and pooled gains, equal-date means, leave-one-test-date-out range, and per-panel concentration by recording. Do not treat rows as independent trials.

## Failure criteria and checks

Require positive pooled bits/return on later EC1 and May, positive on both May dates and at least four of six later dates. Require both transfer panels still positive dropping 061b from training and May still positive dropping the two disputed worksheets in #1170. Report prior B vs A overlap by excluding A beginning before P ends, and sensitivity to removing the largest positive recording. No secondary subset rescues failure.

Challenge timing with the first complete same-A-role call in the same file starting 0.25 to 60 s after B onset (inclusive, omit tied earliest starts), substituting its count into the identical rule on paired opportunities. It uses future information only as a diagnostic and could itself respond to B. For directional specificity require past to beat future in both transfer panels with ≥10 paired changes in each. Otherwise timing is unresolved or contradicted. Report coverage, no causal interpretation. No inference of identities, independent populations, meaning or new discoveries.
