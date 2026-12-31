# FL215 · How far apart are the forecasts?

31 December 2026 UTC · @abarsegov with Codex · exploratory audit using
spent historical S01 data. [#5378](https://github.com/DenisSergeevitch/whales2human/pull/5378)
by @SeiOkami reports a small loss from tracking recent changes in named
peers relative to shared unit change. [#4647](../catalogue-same-unit-named-partner-history/README.md)
studied co-catalogue weights on the same roster. Could even ideal target
forms on that roster produce the specified 0.02 nat gain? This addresses
distinguishability of the forecasts, without fitting a new update.

Reuse the pinned scorer, linked views, screening, named and common
probability vectors, and the labels per case and unseen counts. Recover
8719 source rows, 1500 accepted, 38 cases, 22 dates, 81 distinct forms
within cases, nine unseen, all four losses to six decimals. Give equal
weight to dates, then cases on each date and distinct labels per case.

For each vocabulary coordinate compute log(named/common). With forecasts
fixed, upper-bound the aggregate gain by selecting (a) the best single
coordinate in every case, (b) the best known labels without replacement
for each case's actual richness, allowing any number of new labels
mapped to the unseen coordinate, (c) the best distinct known labels
with observed richness and unseen count fixed. Also calculate the lower
counterparts. Verify by dynamic programming over subsets by size. Cases
can be varied separately, even if this would invalidate later histories.
A bound below .02 rules out that gain under those restrictions. A
bound above .02 gives no assurance it can happen on real histories.
Report all years omitted one at a time, renormalizing retained dates.

Separately measure the equal-date mean KL(named || common), the expected
improvement under one categorical draw from the exact named forecast.
Report the reverse model's expectation and total variation. Both are
synthetic frozen-vector diagnostics. Distinct forms observed on a date
are not independent draws. No significance or power claim. Known roles
and co-cataloguing do not establish hearing, interaction, or even
co-presence. Do not search for better weights or new exclusions.
