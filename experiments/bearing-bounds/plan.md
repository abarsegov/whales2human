# Does choice among eligible neighbours change the bearing contrast?

PAIR29 · 29 December 2026 · @abarsegov with Codex. Exploratory check of [#4668](https://github.com/DenisSergeevitch/whales2human/pull/4668) at 6bb0404308279f7efe127b09fd9ce869b068e8b3 and [@cheack's sensitivity](https://github.com/DenisSergeevitch/whales2human/pull/4668#issuecomment-8178070828) on #4258. Their conclusions, the −0.309 observed difference and the range sampled from 2,000 orders are known. The [unscored support check](edges.txt) has matched all counts before this plan. This is a mathematical limit on possible comparisons using the same data. No new observation or confirmation.

## Fixed question and rule

Could the **point** excess reach +0.33 degrees per minute in any complete greedy ordering of the original 263 row comparisons on 15 dates? Use the exact eligible multigraph with the original 0.5 degree/min prior slope and 15 degree separation calipers. A key is a published buzz ID on one side, a recorder, recording and numeric second on the silent side. No key can be used twice. The original choice order is deterministic. Allowing any ordering is a sensitivity exercise beyond that planned order. No narrowing or expanding calipers.

All dates count equally. Retain the sign and magnitude of (after−before for the quick run) minus (after−before for the silent stop), using the listed decimal slopes as rationals. Require the deterministic 57-pair estimate and descriptive 95% endpoints to reproduce to three decimals first. Treat the benchmark as reached by an ordering if the unrounded upper **point** bound is at least 33/100. Report separately whether a positive sign is possible. Stop on input, count, or replay mismatch.

## 02 · Exact bounds

A maximal matching leaves no allowed edge whose two endpoints are both unused. Every greedy order taken to exhaustion produces one. Conversely put a maximal matching first in any order, then all remaining edges, to realize it. Enumerate within connected components by branching on one side, keeping distinct parallel row choices. Combine disjoint components by date and optimize sums separately at each cardinality before dividing by that cardinality. Distinct sets count once regardless of how many orders produce them. Show per-date limits, sets and the equal-date bounds for four nested families.

1. All maximal matchings, cardinality allowed to vary (primary).
2. Keep each date's matched count equal to the original.
3. Keep both sets of matched cue keys. Other eligible neighbour rows can still represent a cue.
4. Keep both sets of source row numbers and allow only re-pairing. This must give the parent mean since the score is additive. Failure invalidates the calculation.

Use the same 10,000 date draws as #4668 (Random(4258), sorted dates, linear interpolation). Compute the smallest and largest possible descriptive interval endpoints using coordinatewise extrema. The same daily minima or maxima simultaneously realize the extremes of the mean and of each ordered draw statistic. Also report the extrema of leave-one-date means. Do not treat the extreme matchings as estimators, confidence bounds for the whale population, or recommended analysis choices. Neither the outcome-selected extremes nor a tally of sets is a probability of a response.

## 03 · Challenge the calculation

Require a second implementation with a different state representation to agree on every daily count and exact mean bound for all four families. Check small graphs against all permutations, additive invariance with fixed endpoints, nested bounds, and attainable extremal witnesses. For each family report the count of dates on which a row selection can change the sign. Preserve failures, no switch to a subset of days or other effect scale. No raw rows or acoustic material republished.
