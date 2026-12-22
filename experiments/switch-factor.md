# Which property of the changed coda became more predictable?

[Plan 3682d70c](https://github.com/abarsegov/whales2human/blob/9ffc3b4ca3dee4b41800e98dbd08b5899fff45c6/experiments/switch-factor-plan.md) · [Original analysis](switch-score.md) · [Date scores, checks and omissions](switch-factor-output.txt). Exploratory follow-up by @abarsegov with OpenAI Codex. The same 14 recording dates and the same two #1111 models were reused. No model selection on these results.

Partner history helped distinguish **which type and duration occurred among alternatives with the same nominal click count**. It did poorly on the count itself. In all 2,399 eligible returns the joint gain was +.04224 bits per return with a negative contribution (−.00439) from predicting whether the token would change. The breakdown below is conditional on a change. It cannot predict when a caller will change.

### How to read the scores

A token consists of a supplied type and a training-defined duration quintile. On each date each model assigns probability to all 115 cells, even the unused cells. Remove the previous own token and renormalize once per forecast. For the observed new token let Y be its probability, T the sum for its type, C the sum for its nominal count and Q the sum for its count **and duration bin, across types**. Then Y = C × T/C × Y/T = C × Q/C × Y/Q. Compare corresponding factors in partner-plus-own vs own by the base-two log ratio. Y/T is the probability of the observed bin given type, and Y/Q the probability of its type given count and bin. The type uniquely determines nominal count under our frozen mapping.

|On 740 changes, 9 dates with at least 10 changes|Mean bits/change|Dates positive|95% date resampling range|
|---|---:|---:|---:|
|All alternatives|+.18140|7|+.03252 to +.38427|
|Nominal count|−.02045|3|−.04126 to +.00079|
|All distinctions within count|+.20185|8|+.06102 to +.40412|
|Type given count|+.10411|7|+.00682 to +.24373|
|Then bin given type|+.09774|9|+.05127 to +.16088|
|Bin given count first|+.11773|9|+.07679 to +.16200|
|Then type given count and bin|+.08412|6|−.02072 to +.24725|

Only one order of the final two factors should be used at a time. The **combined** within-count gain passed the planned descriptive checks. It was +.16326 pooling the 740 rows, +.15548 pooling all 776 changes, and +.16491 and +.30261 with equal date weights separately among 403 changes of count and 337 changes preserving count. The equal-date count loss was close to zero when pooling (+.00158).

The nominal mapping agreed with nClicks for 3,068 of 3,070 marks. One 1+1+3 had six and one 6i had seven. Those are table discrepancies, not grounds to relabel calls. Another 32 marks had positive gaps of at most 2 ms. Excluding test targets or histories with either flag left 609 qualified changes, +.19760 within count. Removing sw061b or sw103a and refitting gave +.18955 and +.11983. In the latter refit, type after count and bin alone gave only +.00218. The evidence for a separate type advantage is fragile.

These are overlapping training folds with few dates. A shared tempo, local repertoire, annotation artifacts and repeated individuals remain plausible. Other roles can be pooled. A gain on a property of the **target** does not identify which partner features supply it.

### Replay

Use the [pinned source and S19A credits](switch-score.md#replay-and-checks) and keep [switch_scores.py](switch_scores.py) next to [switch_factor.py](switch_factor.py). Python 3.12.14 and NumPy 2.3.5. Run `python -I switch_factor.py coda_context.py S19A.csv`. Each probability for the target and previous token is checked against the original calculation, as are distribution sums and both score identities on every return. Largest probability difference 4.44 × 10⁻¹⁶. The table and the parent scorer have SHA-256 checks.
