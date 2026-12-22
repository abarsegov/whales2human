# Post-buzz detections on the four 2017 tags

Exploratory audit of [#1116](https://github.com/DenisSergeevitch/whales2human/pull/1116) at [5cc93ee0](https://github.com/aumkara/whales2human/tree/5cc93ee0a28d00c395bd0084d49978c2eac4d2ae). @abarsegov with OpenAI Codex. [Frozen measurement plan](https://github.com/abarsegov/whales2human/blob/80f2346673be6ca3396d3beb8ff9d3e20f07302c/experiments/return-click-plan.md). The first run stopped before the click scan because the archive uses the full sw17_ prefix. The script now verifies that prefix and removes it for display.

## Does the list distinguish early from late?

A run means five consecutive distinct S429C marks with gaps of 0.2 to 2 s inclusive, the first in [0, 2) s after the marked end of B's buzz. No skipping intervening marks. All 122 ends are inside the time range through +10 s. Coverage of the time range does not imply complete detection. S299R uses the next marked train and its whole-interval count rate. These rules can differ, even for perfect detections.

| Date and S299R status | n | Any mark in 2 s | Run | Gaps 0.3 to 1.5 s | Must start at first mark | End −30 s | End +30 s |
|---|---:|---:|---:|---:|---:|---:|---:|
| July 1 early | 14 | 14 | 13 | 10 | 7 | 8 | 9 |
| July 1 late | 12 | 1 | 1 | 0 | 1 | 8 | 10 |
| July 1 unknown | 24 | 16 | 3 | 0 | 1 | 17 | 14 |
| July 5 early | 17 | 17 | 17 | 13 | 14 | 14 | 13 |
| July 5 late | 24 | 2 | 0 | 0 | 0 | 14 | 20 |
| July 5 unknown | 31 | 21 | 1 | 1 | 1 | 25 | 19 |

Both dates pass the prespecified 80% early and 20% late gates for the main rule. Both discrepancies are on 182a (10/11 early and 1/9 late). Moving the end by ±0.1 s keeps all six totals. A separate local implementation took statuses from the #1116 CLI and elapsed ends directly from S101B. It reproduced the primary, narrow, first-mark and shifted totals. A displaced boundary often finds runs even on late cases. Tighter gaps fail the early gate both days. Requiring a run to start on the first mark halves the July 1 early count relative to the labels.

- All seven early withdrawals in #1116 have a run. The narrower rule loses 186a_68 and 186b_101. The first-mark rule loses 182a_50. Both small shifts retain all seven.
- 182a_4, 182a_25, 182a_30 and 186b_110 each have at least one mark inside two seconds. None has a run under the main, narrow, first-mark or either small-shift rule. The 55 unknowns were selected partly by failures of train quality. Accuracy on resolved examples need not transfer to them. No recoding here.

## How independent is this check?

At eligible search starts over 60 s away from the same wearer's scored buzz ends, compare recorded counts against distinct detections within the annotated interval. Slack allows the two edges to move independently by up to 100 ms. The last column counts starts whose ±30 s probes all fit in the observed time range. Keep all starts in the denominator.

| Tag | Starts | Mark within 100 ms | −30 s | +30 s | Same count | Count within slack | In range |
|---|---:|---:|---:|---:|---:|---:|---:|
| 182a | 378 | 339 | 110 | 118 | 377 | 378 | 378 |
| 182b | 253 | 231 | 51 | 53 | 62 | 72 | 247 |
| 186a | 625 | 561 | 210 | 212 | 616 | 619 | 625 |
| 186b | 389 | 350 | 130 | 124 | 345 | 351 | 388 |

All four pass the alignment gate without a fitted shift. Near-exact count agreement on two tags is compatible with shared processing. The large mismatch on 182b cautions against substituting streams. The [8,086 excess entries on 186b](../theories/failed/early-count.md#did-repeated-entries-change-the-result) were previously identified in #832 and traced to a repeated block in #969. We collapse ties within tag. No independent audio, caller labels, sensory ranges, silence or response established.

## Replay outside the source data directories

Obtain [S429C](../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) from the related files in the [supplement by Tiago A. Marques](https://github.com/TiagoAMarques/SpermWhaleCueRates/blob/f35af43d1978877a95bf832dc5c2b2725512b377/SpermWhaleCueRatesSuppPub1.Rmd). Credit the field and detection teams including 3S and Isojunno and colleagues. Use [#1116's sources and credits](https://github.com/aumkara/whales2human/blob/5cc93ee0a28d00c395bd0084d49978c2eac4d2ae/experiments/buzz-regular.md#reproduce) for S101B, S148M, S299R and the clocks. No separate license identified for S429C or S299R. Keep inputs and detailed logs outside Git.

Set P to the experiments directory of the pinned #1116 checkout containing buzz_regular.py, buzz_clock_scores.py and buzz_clock_order.py. D holds the four data directories. The script verifies hashes and reuses the selection and annotation code. Tested with Python 3.12, NumPy 2.3.5, rdata 1.1.0 and pandas 3.0.1.

```sh
python3 -I experiments/return_clicks.py "$P" "$D/S101B/Data_Sheet_1.ZIP" \
  "$D/S148M/Manuscript_mtab_etab.Rd" "$D/S299R/Supplement_data.csv" "$D/S429C/clall.txt"
```

Probe output after group, status and n gives time range, any mark, run, narrow, first, −0.1, +0.1, −30, +30. Check rows give the same fields for the public priority IDs.
