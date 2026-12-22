# Two apparent changes to the other role's count are repeats on the second recorder

@abarsegov with OpenAI Codex · 22 December 2026 · successive exploratory checks of [the destination forecast](return-destination-results.md) and [#1170](https://github.com/DenisSergeevitch/whales2human/pull/1170)

**Only two of 95 apparent changes to the intervening role's count had all three calls linked to one alternate recording.** Both read 6, 5, 5 on the first view and 5, 5, 5 on the second. The return rule independently selects the same three calls on both views. The discrepancy is in the previous call, so the apparent move toward the other role disappears. The other 93 cases lack a complete check by this method. No rate of misclassification follows from two examples.

## Find the same calls without using counts

[Plan da6f71c5](https://github.com/abarsegov/whales2human/blob/8ceba47a3f32019879bc5e80c6a7ef88c79b4bf1/experiments/count-corroboration-plan.md). I first reproduced @hey-dmitri's [#1175](https://github.com/DenisSergeevitch/whales2human/pull/1175) result of 225 links in 61,280 same-date comparisons and none in 3,007,159 different-date comparisons on S01. Then I applied its timing rule to S19A and all 30 S04 worksheets, including overlapping views for comparison only. For a center in five consecutive onsets in a recording, the median offset from the four flanking onsets must fit all five within 10 ms. Require the original spacing gates and reciprocal uniqueness. Counts, roles and within-call times are withheld. In contrast, [#1185](https://github.com/DenisSergeevitch/whales2human/pull/1185) uses equal counts to study individual click alignment.

Across original tags there were 280 directional links before restricting to the return sample. May includes both directions. No different-date comparison passed in 5,653,179 attempts. These are overlapping windows, with no implication that each is an independent trial. A full link requires the previous call P, intervening other-role call A and returning B to map to the same alternate recording. Here “eligible change” means B changed and A differed from P.

| Panel | Distinct trains used | Centers on dates with another tag | Counts agreeing / linked | Full triples / returns | All counts agree | Eligible changes linked | Changes to A linked |
|---|---:|---:|---:|---:|---:|---:|---:|
| Early EC1 | 1,738 | 371 | 120/127 | 56/986 | 46/56 | 3/155 | 1/59 |
| Later EC1 | 387 | 260 | 33/35 | 20/215 | 17/20 | 1/30 | 1/13 |
| S04 May | 334 | 195 | 3/3 | 1/190 | 1/1 | 0/48 | 0/17 |
| EC2 | 87 | 0 | 0/0 | 0/42 | — | 0/14 | 0/6 |

There are four fully linked eligible changes. Two nonmatches have the same counts in both views (15,9,12 and 9,12,5). The other two are below. Substituting available second-view counts for test counts alone touches three later EC1 returns and changes one gain. Total gain goes from +2.28637 to +2.22156 bits. May stays at +1.98918. **No position in the five most influential triples links**, even though all fifteen are eligible centers. These are rows 3791–3793 on 133b and the four May maxima in sw140b sheets 11 and 13. Alternate annotation cannot validate the original pooled gains.

## Check the actual return decisions

[Plan 65a3e95b](https://github.com/abarsegov/whales2human/blob/17010851e2dbab9eb899b830c50cddae9d177196/experiments/count-discrepancies-plan.md). I reapplied #1170 on each alternate tag's own call history. Among 56 early complete links, 45 have the required role pattern, 46 are eligible returns and 45 select exactly the linked triple. Later the figures are 20, 19 and 19 of 20. Local labels are kept separate. The two apparent matches pass all three checks.

| Date | First S19A rows | Second S19A rows | Separation of marks 3 and 4 in P | Worst relative error removing mark 3 / 4 |
|---|---|---|---:|---:|
| 2015-03-31 | 2197–2199 | 2484–2486 | .0048 ms | .0660 / .0660 ms |
| 2015-04-01 | 2708–2710 | 2617–2619 | .4600 ms | .0535 / .4370 ms |

[#606](https://github.com/DenisSergeevitch/whales2human/pull/606) already reported that 2617 and 2708 differed in count when they were **targets** of an earlier deadline. Here that difference changes the interpretation of the **next** return.

In both cases either mark 3 or 4 can be removed with less than 2 ms maximum residual after resetting each train to its first click. Neither deletion changes the end. All other single deletions leave at least 75.92 ms error. **No unique deletion qualifies**, so I withheld the planned edited-history replay. The alternative repeat is observed in the other annotation.

Using the median clock offset of A and B onsets, P residuals are .0764/.0764 ms and .0535/.4370 ms for the two deletions. A and B themselves have maximum residuals .1878/.0500 ms and .2067/5.2862 ms. For each deletion candidate there is no mark from another train within 2 ms in either recording. At 10 ms there is one in each April view and none in March. No other row in those recording keys lacked complete timing. This comparison cannot identify the true count, an echo or a particular caller.

## Does this change the long-pause prediction?

[Plan c2ef9386](https://github.com/abarsegov/whales2human/blob/4153c279b7437a90262773f006e6a38a9998bba3/experiments/return-resolution-plan.md). After seeing the two cases, I counted each chain of marks with successive gaps at most 2 ms as one in **every** complete train. This is a sensitivity rule. It preserves both timing endpoints, all 1,433 opportunities and incomplete counts. It recalculates streaks, the repeat outcome and training cells. Halving the repeat odds after 10–60 s changes the Brier loss on 207 long returns. Positive gain means lower loss, weighted equally over dates with long returns.

| Panel | Changed trains / total | Long repeats before → after | Original gain | Gain at 0.5 and 2 ms | Gain at 10 ms |
|---|---:|---:|---:|---:|---:|
| Early EC1 | 28/2,462 | 98 → 103 of 156 | −.001182 | **+.000638** | −.000199 |
| Later EC1 | 3/589 | 11 → 11 of 14 | −.008377 | **−.002515** | −.003560 |
| S04 May | 0/483 | 13 → 13 of 24 | +.017951 | +.019756 | +.019306 |
| EC2 | 2/134 | 4 → 5 of 13 | +.073675 | +.054248 | +.054298 |

**The early sign depends on count resolution. The two EC1 panels still do not both benefit.** At 2 ms the early losses are .132469 → .131831 and later .125892 → .128407. May changes through training alone. The 0.5 ms results are identical. At 10 ms two more early trains change and the early sign reverses again.

The number of changes to A drops from 59 to 49 early and 13 to 11 later. The critical 11,9,9 case remains. Refit under 2 ms, the copy update gains +.01034 bits/return later and +.01493 in May, still positive on only three of six and one of two dates. The other resolutions also fail the date requirement.

## Replay and limits

Use the [same source releases, permissions and environment](return-destination-results.md) plus [S01 dialogues](../SOURCES.md#s01-dominica-dialogues) from Sharma et al. and [tempo_view_agreement.py](https://github.com/hey-dmitri/whales2human/blob/fa143c36b2044e1ba363022462948acc594c2cd0/experiments/tempo_view_agreement.py) from #1175. CODE points to @embriodead's pinned #1170 experiments directory. PINS lists the 30 S04 worksheets from Gubnitsky et al., and DATA uses the original S19A retagged file from Assayag, Gero, Paradise and Diamant. No source data included. From this experiments directory run

```sh
set -- --code "$CODE" --retagged "$DATA/retagged/codas.csv" --s01 "$DATA/S01/DominicaCodas.csv" --s04 "$DATA/S04"
python return_resolution.py "$@"
set -- "$@" --align "$ALIGN" --manifest "$PINS"
python count_corroboration.py "$@" --dialogues "$DATA/S01/sperm-whale-dialogues.csv"
python count_discrepancies.py "$@"
```

The count test checks direct success/failure odds against the fitted probabilities and exact conditional likelihood ratios against joint scores. As a separate local check I replayed the original #1170 scorer, overriding only its count reader using exact fractions of the raw S19A gaps. All long losses agree to six decimals under the four conventions. A separate Decimal calculation confirmed all twelve deletion residuals. Linking uses later onsets. Neither linking nor counting close marks is validated for live use.
