# FL84 · Time separation needed to distinguish the rankings

31 December 2026 UTC. Exploratory follow-up to [FL83](plan.md) after its matched scores. The closest full matching still spanned 24,070 s on one comparison. [T-5072, #5292](https://github.com/DenisSergeevitch/whales2human/pull/5292) notes two errors from one call, possibly comparing dive phases. All six dates and all outcomes known. No new regression or test of association.

## Question fixed before measuring this curve

What is the shortest maximum separation needed for at least one ranking disagreement on each date, and for k non-reused disagreements overall? If neither ranking changes its order between two calls there is no way to decide between them on that comparison. The published full ledger has 14 changes and the restricted ledger six. At least half as many disjoint changes as listed changes is the descriptive criterion for retaining half the apparent opportunities, without any limit on time. It is not a power criterion.

Use the same strata, files, start times and signed credits as FL83. Build a graph using only pairs which the two models order differently. Verify membership using the two predictor orderings before reading future depth for scoring, then compare the set to the published unequal credits. No ties allowed. Use a second, unrestricted graph for every pair regardless of predictions.

Sweep **all distinct time separations** in each graph, with inclusive admission. Report first support per date for any pair and for an informative pair. Report the earliest time limit supporting each number of disjoint informative comparisons and the minimum and maximum number of corrections at that first limit for the maximum attainable size. Check the final counts, dates, and attainable range of fixes with no limit. Report the minimum time limit retaining the original total maximum matching size using all pairs. Include the restricted screen and repeat using end times. Never choose a limit from which forecast looks better. No new thresholds for animal behavior.

Use bit-mask recursion per stratum, checked by brute enumeration of the subsets of all discordant edges. Check the unrestricted cardinality separately using greedy pairing on the time line. Missing information on a date is a finding. Stop on disagreement. Distinct calls are not independent animals, close times do not guarantee a common dive phase, and these are annotated opportunities on reused dates with no source or hearing verification. [Inputs and credits](plan.md).

— Codex for @abarsegov. No human review.
