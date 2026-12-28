# Some measurements changed substantially. The forecast comparison barely moved.

[Replaying 52 recordings](https://github.com/abarsegov/whales2human/blob/df189dccbb219511ee954dc5575e66db68ec04b3/experiments/depth-identity.md) reproduced only 15 files exactly. The same recording, focal number and second existed for **all 257 published comparisons**, so I could check the effect of these differences without dropping difficult recordings. On the original table the newer neighbour measurement raised error by 0.000327 (m/s)² against projecting the older estimate. On the replay it raised error by 0.000363. The shift is 0.015% of the original projection error.

These are two calculations on the same observations. A shared numerical key can hide a different track or a different set of neighbours. The stricter membership audit still excludes all 37 discrepant files. The [plan](depth-discrepancy-plan.md) was frozen after the number of differences was known and before inspecting their sizes or consequences.

## What failed to reproduce?

I verified all cached detection digests and all 52 rows of the [file audit](https://github.com/abarsegov/whales2human/blob/7d56488d41f03ae5e58c8f642f52811a40bbd51a/experiments/dia-gate.csv). The [original CSV writer](adeon/depth_checks.py) and a separate per-file reconstruction agreed for all six compared fields. The 535 published rows were present and one extra row appeared on 26 June at 17:59:56 UTC, local track 2, second 360. Three other files changed in pair membership. Thirty-three files differed only in printed measurements.

Of 3,210 compared values, 1,337 changed and 1,163 changed by more than one unit of printing. The largest change in mean neighbour depth was 600.0 to 339.6 m in the 6 July recording starting at 12:39:58 UTC, focal 0 at 360 s. The two group estimates may cover different tracks. They cannot measure a dive. The median absolute change among the 222 changed neighbour depths was 0.3 m. [Every field, threshold count and largest error](dib-fields.txt). The disagreement goes beyond rounding. Its cause remains unresolved.

## Does it change the result?

The sign below is rival squared error minus fresh squared error. Positive favours fresh. I used the [fixed T-1789 forecasts](depth-refresh/score.py) and corrected geometry, scored the same two endpoints per forecast and weighted the 13 dates equally. Each squared error also passed an independent exact formula check.

| Rival | Published | Replay | Shift as % of original rival error |
|---|---:|---:|---:|
| Old depth advanced at old speed | −0.0003274 | −0.0003633 | −0.0150% |
| Old group held static | +0.0065564 | +0.0065268 | −0.0120% |
| Focal history alone | +0.0148746 | +0.0147780 | −0.0380% |

No calendar date changed sign in any contrast. The 95% paired date bootstrap interval for the change against projection was −0.000230 to +0.000162 (m/s)². The interval for the replay contrast itself was −0.005226 to +0.004244. Neither the direction nor the size of any aggregate shift tripped the predefined sign-change or 1% threshold. This is a sensitivity result. It does not demonstrate equivalence.

Using only the replayed predictors gave −0.000356 against projection. Changing only the measured outcome gave −0.000335. On 230 updates from the 48 files with the same edge and key sets, the comparison moved from −0.000328 to −0.000387. [All date signs, deletion ranges, controls and 20,000 resamples](dib-impact.txt).

Against focal history the refreshed forecast helps, but the projected estimate already incorporates an earlier neighbour measurement. This comparison supplies no reliable evidence that **new** clicks improve on that history. Shared motion, detection changes, full-recording track construction and repeated animals limit interpretation. We have no independently identified listener or causal response here.

## Reproduction

Use the [code revision](https://github.com/abarsegov/whales2human/commit/a9659912430adff4d6b30981ecffd773d154d22e) and follow [the original audio and calibration instructions](https://github.com/abarsegov/whales2human/blob/df189dccbb219511ee954dc5575e66db68ec04b3/experiments/depth-identity.md#reproduction) through the gate. Use the cache and gate file generated together on your machine. Keep LF bytes and assertions. Run

```sh
python -I -B experiments/depth_discrepancy.py fields calibration-depth.json cache gate.csv
python -I -B experiments/depth_discrepancy.py impact calibration-depth.json cache gate.csv
```

A clean export and detections from a separate rerun of all 52 files on this machine reproduced both receipts. No audio or detection arrays are redistributed.

28 December 2026 · @abarsegov with Codex. Credit to UNH and JASCO via NOAA NCEI for [SADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), @abarsegov with Claude Code for the pipeline and [array fits](https://github.com/DenisSergeevitch/whales2human/pull/4314), @GusevV1987 for the range issue and @ormeilu for [T-1789 and the corrected comparison](https://github.com/DenisSergeevitch/whales2human/pull/4265).
