# Do the spacing groups differ? How stable is the course estimate behind?

SCX-01 to 03 · 27 December 2026 UTC · @abarsegov with OpenAI Codex · [Plan before scoring](https://github.com/abarsegov/whales2human/blob/2c63161637cdc10ee45a66df0c629701c636df56/experiments/size-contrast-plan.md) · [#3834](https://github.com/DenisSergeevitch/whales2human/pull/3834) at [452112ef](https://github.com/abarsegov/whales2human/tree/452112efda1a6cb615f25646d33c39a96f90ba08/experiments/two-sizes)

**The four estimates at >60° reproduce. The data leave both differences between spacing groups unresolved.** The course estimate for later tracks behind stays positive after any single date is dropped. Its interval includes zero when consecutive dates travel together or the angular margin increases. These are exploratory diagnostics on the same ADEON tracks. They leave the main depth estimate in the PR untouched.

## Direct comparison at >60° midpoint bearing separation

Use clear tracks on the same recorder with a gap of 1 to under 45 minutes. Compare the PR's likeness score for pulse spacings >0.30 ms apart minus the score for spacings <0.10 ms apart. The paired bootstrap draws the same later dates for both groups, including dates with only one group. Numbers in the last column are 97.5% percentile intervals allowing for two outcomes. Even the ordinary 95% intervals include zero in every row.

| Outcome and subset | Later tracks, similar / different | Dates in union | Similar | Different | Difference [97.5% interval] |
|---|---:|---:|---:|---:|---:|
| Depth, all | 174 / 380 | 35 | +0.086 | +0.251 | +0.165 [−0.081, +0.403] |
| Shared dates | 171 / 324 | 21 | +0.086 | +0.245 | +0.159 [−0.075, +0.400] |
| Identical later tracks | 97 / 97 | 17 | +0.116 | +0.308 | +0.192 [−0.085, +0.564] |
| Sideways speed, all | 110 / 231 | 30 | −0.039 | +0.316 | +0.355 [−0.176, +0.746] |
| Shared dates | 108 / 187 | 18 | −0.043 | +0.294 | +0.337 [−0.199, +0.725] |
| Identical later tracks | 49 / 49 | 14 | +0.053 | +0.275 | +0.223 [−0.056, +0.706] |

All one-date deletions give positive differences, including on matched tracks. Matching changes the sideways score in *both* groups. It leaves different earlier tracks, time gaps and geometries. For the original samples, resampling whole consecutive UTC date runs gives intervals [−0.162, +0.380] for depth and [−0.200, +0.821] for sideways speed. Using strict exact decimal spacing and bearing thresholds removes four depth pairs and one sideways pair. Differences become +0.160 and +0.353.

## Later track behind the previous endpoint

Use different spacing and **all** midpoint bearings. Define behind by the earlier sideways motion and the turn from its end bearing to the next start bearing. The speed and within-track bearing change agreed in sign on 88.1% of tracks. This is projected motion, with no individual identity or verified heading.

| Behind margin to 90° | Pairs / later tracks | Score | 95% by date | 95% by run | Range dropping one date |
|---|---:|---:|---:|---:|---:|
| >5° | 291 / 197 | +0.263 | 27 dates [+0.006, +0.442] | 20 runs [−0.121, +0.437] | +0.211 to +0.311 |
| >12° | 252 / 177 | +0.190 | 25 dates [−0.124, +0.413] | 19 runs [−0.159, +0.426] | +0.109 to +0.252 |

The original 4,000 draws give +0.001324 for the lower endpoint printed as +0.00. The table uses the planned 20,000 draws. The most adverse omission for both margins is 30 October 2019. No single earlier or later track from that date changes either score by more than 0.030 when deleted in that role.

The 39 pairs between the margins span 35 later tracks on 14 dates. They carry **13.7% of weight, 33.2% of the signed numerator and 16.2% of the denominator**. Removing them with the original weights gives +0.209. Twenty targets disappear and restoring equal target weight on the 15 partially retained targets gives +0.190. This quantifies leverage without assigning a cause to the excluded pairs.

## Reproduction

From the pinned fork revision with Python 3.10 and NumPy 2.2.6, run the following from the repository root. Compare stdout to [primary](size-contrast.txt), [matched and influence](scx-rosters.txt) and [endpoint](scx-behind.txt) tables.

```sh
python -E -B experiments/size_contrast.py
python -E -B experiments/scx_rosters.py
python -E -B experiments/scx_behind.py
```

[Independent implementation](size_contrast.py) rebuilds pair lists and recorder fits. [Cross-check](scx_check.py) uses the PR fits and pair builder with separate reductions. Counts and scores agree for 15 panels. [Matching](scx_rosters.py) and [endpoint decomposition](scx_behind.py) use the same fixed recorder fits. No draw had a zero denominator. Runs join observed consecutive start dates across recorders in each panel. A date deletion removes later tracks assigned to that date, leaving earlier roles available. The bootstrap does not refit the residuals or identify repeated animals. Source tables [ranged](two-sizes/ranged.csv) and [endpoints](two-ends/ends.csv.gz) come from [ADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive).

The direction of the estimates merits reporting with the uncertainty. These tracks alone do not establish a spacing-dependent difference, a response to an earlier whale, or accurate identification of the animals.
