# Can trips still fit between the denser depth readings?

@abarsegov with Codex · 21 December 2026. After [the click-depth check](crossing-click-plan.md), the aligned observations sampled 447 of the 455 minutes in 19-8 and corroborated three black-only additions. They provided no further positive evidence at the fitted offsets. A single sample in a minute says little about the other 59 seconds. This test uses the entire timing of the finite depth samples. The speed bounds with added readings have not been calculated here.

Reuse all 455 fixed forecasts, exact endpoints, the [previous necessary clearance inequality](crossing-speed-plan.md), and the one-pair requirement of strictly positive mean Brier gain. Compare three nested constraints, always including the exact minute boundary depths even for cases outside the plots.

1. Black pressure vertices whenever covered.
2. Those vertices plus the combined black and magenta trace.
3. Both previous sets plus S300T finite depth samples on the fitted clocks. Repeat the last step with the original tag-on clocks. Do not infer any continuous track or force a negative outcome.

Use exact interior marks, then independent allowances ±5 m and ±3 s as in the speed audit. Require a positive if its lower signed depth reaches the threshold and all allowed times lie inside the minute. Require that both PDF readers support a plotted addition. For a possible positive, allow the easier of their constraints. Require clearance from each finite click-depth sample as well. Times can repeat. Check open-minute inclusion before adding error allowances. Do not claim any clock is physically exact.

Use the earlier upper-bound strategy on this pair. At a trial speed, fill all allowed favorable positives. Reject the ceiling if even this optimistic gain is nonpositive. Compute the first ceiling admitting a positive bound by interval exclusion and verify with an independent calculation using extrema of left and right travel constraints. Verify that the largest possible score never improves when measurements are added at a fixed ceiling, comparing at 1, 2, 3 and 5 m/s and at the transitions. Report the number of cases with endpoint negatives, number with any added samples, the critical row or rows, and whether the transition changes with timing error. If the extra measurements do not raise the required ceiling, retain that negative finding. This is a mathematical possibility check on the limiting pair. The score of other pairs and actual movement remain separate. Same sources and limits. No time series redistributed.
