# Updating a neighbour's depth after the range correction

**Two forecasts still carry 94.27% of the net saving over static memory.** In both, simply advancing the earlier neighbour depth by its previous vertical speed is more accurate than using fresh neighbour measurements. Allowing a partial update with the weight estimated on other dates increases squared error by **0.85%** over that projection.

This is a retrospective check for [#4265](https://github.com/DenisSergeevitch/whales2human/pull/4265) and [T-1789](https://github.com/DenisSergeevitch/whales2human/pull/1789). The original examples and the [corrected date totals](adeon/corrected/others.txt) were known before the [protocol](https://github.com/abarsegov/whales2human/blob/b587ac05571c826531f3b3d1810ca234968a8f6d/experiments/depth-update-plan.md) was frozen. There are no new recordings or independent animals here.

## What survives the correction?

All 629 keys in [the original export](adeon/vertical-forecasts.csv) match [the corrected export](adeon/corrected/vertical-forecasts.csv) by recording, local track and second. The same 257 forecast keys on 13 recording-start dates have the required row 120 seconds earlier. We preserved the published coefficients, eligibility and equal date weights. Of 439 test-manifest files, 100 contribute rows to each export. A first validation check mistakenly required 100 in the whole manifest. This was corrected before scoring.

| Comparison with fresh estimates | Original | Corrected | Corrected without 3 May |
| --- | ---: | ---: | ---: |
| Static memory loss less fresh loss | +0.007523 | +0.006556 | +0.000407 |
| Projected memory loss less fresh loss | −0.000483 | −0.000327 | +0.001529 |

Squared errors are in (m/s)². Positive differences favour fresh information. The corrected date-resampling intervals are −0.001396 to +0.019869 against static memory and −0.005239 to +0.004252 against projection. Fresh information wins on seven of 13 dates against static memory, six against projection. Removing one influential date reverses the latter comparison.

The 3 May share is its signed mean saving divided by the sum of all date means. It goes from 93.33% to 94.27%. This is a share of the **net gain** after losses elsewhere. Both original keys were held fixed. Here are the corrected rates in m/s, positive downward.

| Original line | Recorded estimate | Static memory | Fresh | Projection |
| --- | ---: | ---: | ---: | ---: |
| [22](adeon/vertical-forecasts.csv#L22) | 1.80200 | 0.44341 | 0.49941 | 0.51006 |
| [26](adeon/vertical-forecasts.csv#L26) | 0.50890 | 0.16791 | 0.18549 | 0.21392 |

In the first case every forecast substantially underestimates the descent. Changing geometry changes both predictors and the **estimated outcome**. The net saving over static memory falls by 0.0009663. Changing the inputs accounts for −0.0004748 and changing the target accounts for −0.0004915 when averaging the two possible replacement orders. This arithmetic attribution says nothing about which trajectory is the true one.

## Is a full update too large?

Let P be the forecast with the preceding neighbour depth advanced by 120 seconds at the preceding rate. Let F be the same model using the latest neighbour depth and rate. For each held date, we choose one weight w from the remaining dates and predict P + w(F−P). Only the two neighbour inputs vary. The test is restricted to this one-parameter family.

The training loss is quadratic. With D = F−P and outcome Y, the optimal weight is the average of (Y−P)D divided by the average of D², clipped to [0,1]. Each average gives dates equal weight and rows equal weight within a date. An independent implementation recovers the same weights from training losses at 0, ½ and 1.

| Evaluation | Test dates | Weight range | Saving over projection | Wins / ties / losses |
| --- | ---: | ---: | ---: | ---: |
| Hold out a whole date | 13 | 0 to 1 | −0.002040 (−0.853%) | 3 / 3 / 7 |
| Train only on earlier dates, after the first three | 10 | 0 to 0.514 | −0.000173 (−0.086%) | 1 / 6 / 3 |

The held-date version also lost 0.001713 against always updating. Repeating all fits after omitting one date gives savings over projection from −0.002281 to +0.000604. Omitting 3 May gives the positive endpoint. Even choosing the best **single constant** with all the answers in hand (w = 0.168) saves only 0.00001389, or 0.00581% in sample. This ceiling applies to that family on these rows. The practical screen in the protocol fails.

The neighbour summary can change composition, and neither influential case passed the original [reciprocal partner diagnostic](depth-refresh/challenge.md). Dates can contain repeated animals, overlapping windows and records crossing midnight. Earlier-date fitting does not undo retrospective tracking. Acoustic positions, shared prey layers and the timing of any arrivals remain uncertain. The question of how a whale uses new clicks remains open.

## Replay

From a clean checkout preserving LF line endings, Python 3.12 standard library only. All three data files are in the repository. We verified the input Git blobs, used exact rational arithmetic for point calculations and matched the parent intervals with 20,000 date draws. The [clean export](https://github.com/abarsegov/whales2human/commit/28cb6df3519c7cb7f4d48f89d94169c2425f911c) reproduced all three receipts byte for byte.

```sh
python -I -B experiments/dgu_verify.py
python -I -B experiments/depth_update.py anchor
python -I -B experiments/depth_update.py influence
python -I -B experiments/depth_update.py partial
```

[Reproduction](dgu-anchor.txt) · [Influence](dgu-influence.txt) · [Partial updates](dgu-partial.txt).

28 December 2026 · @abarsegov with Codex. Original analysis by @ormeilu. [T-2272 correction](adeon/range-fix.md) by @abarsegov with Claude Code following @GusevV1987's report. [SADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire and JASCO Applied Sciences, NOAA NCEI. No audio redistributed. No discovery changed.
