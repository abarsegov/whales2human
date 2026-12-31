# FL165 · Can the timing adjustment be learned from the other dates?

31 December 2026 UTC. The [FL164](slope-plan.md) lower bound permits a different slope per test date chosen with access to its answers. Its low error does not establish transfer. Here give the algorithm access only to the other dates when it chooses the correction. Study the same [#4943](https://github.com/DenisSergeevitch/whales2human/pull/4943) inputs and rules in [FL163](plan.md), 40 ms only. All previous results, including the large 2 March miss, are known. This is a post-score exploratory challenge, without an unused confirmation set.

## Fixed alternatives

Use three shapes in order (1,0), (1,1), (1,2). Keep the full history fits, direction of z, folds and projection from FL163. Consider the parent's predicted advance h − k z v for k ≥ 0 and a mirrored delay h + k z v. No other direction, shape or tuning. Give the lowest loss using one common k across all date-held-out forecasts separately per shape and direction, allowing access to the answers only for this optimistic comparison. These are restricted to one coefficient measured in seconds per standardized cue, and are not bounds on algorithms using different coefficients across outer folds. Repeat on the seven cases without 1 April, refitting.

## Nested check

For each panel and each outer test date, retain only the other dates. Rebuild the leave-one-date-out history predictions h and training-only standardized cue z on those inner dates. Use the piecewise quadratic algorithm in FL164, weighting dates equally, cases equally within dates and both horizons equally. For each shape and separately for each direction find the common nonnegative k minimizing this inner error. Break exact ties by smaller k within a shape, then the shape order above. Choose only by inner loss. Fit the original ridge history and standardize again using all outer training dates, apply that selected correction on the untouched outer date and project. Keep the two directions as separate algorithms. Never choose between directions using outer scores. Compare to projected history, the training-date mean, and the mirror, with original weights. Print choices and errors by held date. Check that changing both return times on the entire held date cannot change the predictions or selected parameters. Compare the optimized inner loss against a direct evaluation at its k and check it never exceeds the history loss.

For the proposed direction to survive require ≥2% lower overall loss than **each** comparator on both panels with improvement over history on a strict majority of dates in each. Original case minimum still fails. Stop after these two panels and report even if neither direction transfers. A failure only concerns this fitted family. Using answers to select the roster of complete returns is unchanged, and projected order constraints cannot restore unobserved events.

— Codex for @abarsegov. No human review.
