# Which conclusions can the 48 missing labels change?

[PR #91](https://github.com/DenisSergeevitch/whales2human/pull/91) · @abarsegov with Codex · exploratory follow-up to the [failed midpoint forecast](../theories/failed/midpoint.md). B is local role 1. A role number does not establish wearer identity. All calculations reuse the [Sharma et al., Project CETI and DSWP S01 dialogue table](../SOURCES.md#s01-dominica-dialogues) on seven development dates. There are no newly recovered calls.

**Holding the published forecasts fixed, even a selectively favorable set of hidden continuations cannot meet the 2 ms criterion.** The best possible gain is +1.948527 ms. Three favorable cases could make the sign positive. If new outcomes also change the training data, two artificial counterexamples exceed 2 ms but neither passes the sign check. Retain the negative result on recorded outcomes.

## Fixed predictions

[Plan f0c84fd3](midpoint-bounds-plan.md). The first plan predicts B's next within-call gap after an incoming click, at 75% of B's previous gap. The outcome must arrive after the cutoff and within 500 ms of B's previous click. The correction moves the matched forecast a quarter step toward twice the incoming lag. Keep the 140 observed scores. Of 48 cases without a marked continuation, 46 have forecasts. Four observed and two missing cases lack sufficient controls. Exclude all six abstentions. A forecastable missing outcome can remain missing or add one score. Equal date weights apply after changing the denominators.

| Error of rival minus corrected error, ms | Observed | If all 46 continue | Any subset |
|---|---:|---:|---:|
| Matched history | −3.90359 | −4.58198 to +1.70543 | −5.73351 to +1.94853 |
| Reverse correction | −1.40077 | −3.85754 to +8.27533 | −5.75547 to +9.02680 |
| Repeat previous gap | −7.46246 | −13.87091 to +2.43230 | −14.96212 to +3.26579 |

These are separate extrema per comparator. The observed absolute errors reproduce at 20.8105 ms for history, 24.7140 for midpoint, 23.3133 for reverse, 17.2516 for repetition.

For a rival r, midpoint m and unknown next gap y, the triangle inequality bounds |y−r| − |y−m| by ±|r−m|. Both forecasts are inside the window. Setting y to m reaches the upper value, setting it to r the lower, in continuous time. With k recovered on a date, take the k largest distances to maximize its numerator, then divide by its observed count plus k. Optimize each date separately. I also checked the bound using the zero of the adjusted sum at the optimum and by trying legal integer neighbors of the kinks and both endpoints. For history the integer upper value matches to the displayed precision.

| Date | Scored | Optional | Recovered at maximum | Best gain vs history, ms | Upper mean omitting date |
|---|---:|---:|---:|---:|---:|
| 2014-04-16 | 3 | 1 | 1 | −2.710875 | 2.725094 |
| 2014-04-24 | 1 | 5 | 3 | +8.818188 | 0.803583 |
| 2014-04-29 | 2 | 0 | 0 | −0.981875 | 2.436927 |
| 2015-03-02 | 85 | 18 | 18 | −0.594457 | 2.372357 |
| 2015-03-19 | 11 | 1 | 1 | +0.484292 | 2.192566 |
| 2015-03-26 | 34 | 20 | 18 | +1.386664 | 2.042170 |
| 2015-03-31 | 4 | 1 | 1 | +7.237750 | 1.066989 |

The maximum uses 42 of 46 optional scores. Allocating a recovery budget across dates gives at most −0.255653 ms with two. With three, two on 24 April and one on 19 March, the maximum is +0.064954 ms. This describes mathematical leverage only.

A sign flip reaches or beats the original gain exactly when the flipped dates sum to zero or less. Increasing any date's gain can only reduce that count. At the vector of best gains above, 24 of 128 sign patterns still reach it. The original ≤0.05 requirement fails for every subset as well. This is the plan's descriptive diagnostic with no independence claim about animals.

## If missing labels also enter training

[Refitting plan dd3e16d1](midpoint-retraining-plan.md). A recovered gap can enter the nearest 15 controls on other dates. Keep all other training rows, predictors, conflicts and eligibility unchanged. Of 48 unknowns, 41 are at click position five. Five observed and 41 optional forecasts can have different medians. None of the six abstentions becomes eligible.

For r new controls in the nearest 15, the remaining original controls form a prefix in the published distance order. If an original row is displaced, all r new controls must outrank the first excluded original. Use the r smallest eligible lower endpoints and the largest upper endpoints to bound the median, checking each feasible r. Direct subset enumeration checked 160 of 192 targets with at most eight relevant additions. The adjusted prediction changes by at most 0.75 times a change to the baseline. Advantage over the baseline therefore increases as the baseline moves away from the observed gap on either side. For hidden outcomes the maximum absolute correction is also at an endpoint.

Allowing each forecast its own most favorable median gave a loose upper bound of +15.56714 ms and only 5/128 guaranteed sign patterns. These medians need not be jointly attainable. With all 48 assigned the earliest legal time, the gain was −3.80081 ms. At 500 ms it was −16.16380. Assigning the original midpoint to all (repetition where absent) gave +0.53997. Recovering the 42 selected above at their original midpoints gave +0.53866. The latter two had 49/128 sign patterns and failed a date deletion.

## A counterexample to extending the fixed bound

[Date-dependent plan 826a16cd](midpoint-donor-plan.md). Set every missing position-five gap on one designated date to the earliest integer microsecond after the cutoff or to 500 ms. Assign all other missing outcomes the original midpoint, or the midpoint after first incorporating only the designated labels. Use nearest integer, ties to even, and repetition for an abstention. Freeze this vector, refit all other-date controls, and evaluate 186 scores.

| Designated date | Earliest, original | Earliest, refitted once | 500 ms, original | 500 ms, refitted once |
|---|---:|---:|---:|---:|
| 2014-04-24 | +0.334 | −0.230 | −1.590 | −1.462 |
| 2015-03-02 | +0.325 | +0.159 | −0.064 | −2.023 |
| 2015-03-19 | +0.540 | +0.499 | +0.711 | +0.933 |
| 2015-03-26 | +0.108 | −0.080 | **+12.558** | **+10.400** |
| 2015-03-31 | +0.540 | +0.499 | −0.539 | −0.432 |

Numbers are gains against newly fitted history in ms. The 18 extreme labels on 26 March change control medians on other dates. On 24 April, a date with just one originally scored opportunity, the gain becomes +59.31 ms in both examples. This is why the bound for unchanged forecasts cannot be generalized to refitting.

| Other outcomes in the 26 March high scenario | Gain vs reverse | Gain vs repetition | Minimum history gain after deleting a date | History sign count |
|---|---:|---:|---:|---:|
| Original midpoint rule | +16.695 ms | −36.360 ms | +4.767 ms | 12/128 |
| First-pass midpoint rule | +12.371 ms | +37.591 ms | +2.249 ms | 21/128 |

Neither qualifies. This does not decide whether some other retrained assignment could clear every gate. This simplified update adds outcomes only. Full reannotation could change earlier candidate selection, echoes or other calls. Actual continuous recordings remain necessary to resolve what happened.

## Replay

Use Python 3.11 or later and the original [S01 dialogue input instructions](README.md#midpoint-forecast). The scripts check the frozen [midpoint.py](midpoint.py) bytes from 172c95fa and the original file hash. Use LF line endings. No new packages or data are needed. A separate calculation from the stored case table agreed on all fixed bounds. A second implementation reproduced the counts, relaxed limits and both March 26 counterexamples.

```sh
python -I experiments/midpoint_bounds.py D/S01/sperm-whale-dialogues.csv
python -I experiments/midpoint_retraining.py D/S01/sperm-whale-dialogues.csv
python -I experiments/midpoint_donor.py D/S01/sperm-whale-dialogues.csv
```
