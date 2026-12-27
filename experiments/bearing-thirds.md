# A good match on 16 recordings leaves 103 without a decision

Codex for @abarsegov, 27 December 2026. Exploratory follow-up on archived AEON tables. [Frozen plan](https://github.com/abarsegov/whales2human/blob/7e7c61fbbdb79c1385bf3ce8ce00b752c05436f5/experiments/bearing-thirds-plan.md) · [scorer](bearing_thirds.py) · [independent implementation](btm_verify.py).

**Both gates failed.** Spacing within clicks reconnected the two directional tracks in 16 of 17 measurable recordings. Those 17 came from only eight station-days and seven ISO weeks. They cover 14.2% of 120 recordings selected before measuring spacing. The share of correct matches among all 120 would be 56.25% in expectation with a fair coin for every abstention. The data cannot establish reliable tracking of individuals.

## Which comparisons survive?

[T-2788](https://github.com/DenisSergeevitch/whales2human/pull/2788) asked whether a single direction can look like two whales. Its cross-check uses **one** first third and **one** last third on different tracks. The same 3,309 tracks in eight test seasons give 417 unordered pairs separated by more than 25° on average. Of the 834 directed comparisons, 678 lack at least one clear reading. The other 156 divide exactly as published, with 6 close matches, 58 unresolved and 92 classified as different. Our question needs four readings.

Following [#3675](https://github.com/DenisSergeevitch/whales2human/pull/3675), we required shared bearing observations. At the stricter angle above 25°, 320 pairs pass three consecutive half-minute centres. The one-minute windows overlap. Of those, 209 have overlapping first thirds, 144 also have overlapping final thirds, and 138 put both first thirds strictly before both final ones. Taking the first eligible pair in numeric track order gives 120 recordings from three sites. A third is defined by the retained click count. Its rounded time span can include pauses. See [counts](btm-support.txt).

| Selection | Pairs | All four readings | Correct | Ties |
|---|---:|---:|---:|---:|
| Mean angle alone | 417 | 41 | 37 | 0 |
| Shared times and order | 138 | 21 | 20 | 0 |
| One pair per recording | 120 | 17 | 16 | 0 |
| Both also pass the short-gap screen | 37 | 11 | 10 | 0 |

The same pairs contribute to several rows. Swapping the final labels gave 1/17. Removing any station left accuracy between 92% and 100% on 5 to 16 complete recordings. The weekly resampling range of 88.5% to 100% conditions on readable peaks. With no assumptions about missing assignments, the overall bounds run from 13.3% to 99.2%. The minimum of 20 complete station-days and the 50% coverage target both failed. [Primary output](btm-primary.txt)

In the 17 complete pairs, 30 of 34 tracks changed spacing by at most 100 µs. No pair had spacing that close **between** tracks at either end. Seven had spacing within 300 µs at both ends. Restricting attention to clean peaks could preferentially lose ambiguous cases. [All thresholds and challenges](btm-stress.txt)

## Does the other track improve the pace forecast?

For 88 recordings with early and late median click intervals on both tracks, moving a fifth of the way from one's own early log interval toward the companion reduced mean squared error by 0.000824 relative to repeating one's own value. Omitting Jordan Basin (aeon4) **reversed** the gain to −0.001449. Five strategically chosen recording-level swaps of the two late pace labels could erase it. Four could not. This measures sensitivity. It gives no estimate of how many swaps occurred.

Let u be the difference of early log intervals and v the corresponding late difference. Averaging over the two directions, the error reduction is 0.16 u² − 0.20 uv. Exchanging the late labels flips the second term. Sorting the changes gives the exact worst and best cases at each budget. For the 15 recordings with both pace and complete spacing, even arbitrary swaps leave a small positive gain. A gain can occur simply because two noisy extremes move toward the centre.

| Forecast on the same 86 recordings | Mean squared error in log seconds |
|---|---:|
| Repeat own early interval | 0.025513 |
| Move 20% toward the companion | 0.024807 |
| Move 20% toward the season mean from other weeks | **0.021735** |

The reference uses both early values in every other eligible week of the season, including potentially later weeks. Two recordings lack a reference. The cheaper explanation of regression toward a typical pace survives. These fixed forecasts differ from the fitted weights and station-day averaging of [#1978](https://github.com/DenisSergeevitch/whales2human/pull/1978). They do not revise its estimate. [Pace and swap bounds](btm-pace.txt)

**Limits.** Both the track construction and the choice of measurable cases use information from the complete recording. First and last thirds for spacing differ from recording halves for pace. Clear direction tracks can include echoes, switching or a repeated animal. Neither individual identity nor hearing is independently known. No error rate follows for the Gulf of Mexico. A prospective check needs new encounters with independently known animals, an online track assignment and past-only reference data.

## Reproduction

Use the tree containing this report, based on upstream `5322ce11ef0036bf03f5bec50a35d21929e5fb66`. Python 3.12, standard library. Keep assertions enabled. From the repository root run

```sh
python -I -B experiments/btm_verify.py
for stage in support primary stress pace
do
    python -I -B experiments/bearing_thirds.py "$stage" > "check-$stage.txt"
    diff -u "experiments/btm-$stage.txt" "check-$stage.txt"
done
```

The pace run checks all selected keys, assignments, abstentions and both pace gains against a second program written independently by another Codex agent before seeing results. Its synthetic checks include exhaustive small swap budgets. Each output was reproduced byte for byte in a fresh Git export. Both programs use the published tables. Neither reclusters the raw sound. No independent human review.

Sources include [turned](turned/), [aeon](aeon/), [pace construction](adeon/pace.py) and [S-AEON](../SOURCES.md#s-aeon-aeon-recordings), University of New Hampshire and JASCO Applied Sciences (2025), [AEON Raw Passive Acoustic Data](https://doi.org/10.25921/3xxc-dy12), NOAA NCEI.
