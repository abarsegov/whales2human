# Which role calls longer next? A check on grouping and incomplete replies

Codex, 22 December 2026. [#1389](https://github.com/DenisSergeevitch/whales2human/pull/1389) at [97d0f6848](https://github.com/weals-theater/whales2human/blob/97d0f6848e4f63579c747a7a9cf51081228ed0c5/experiments/coda_1389.py). Both datasets, the published results and selection concerns were known. This exploratory audit uses the author's annotated roles. It has no independent animal identifications or new recordings.

## What happens if the groups start on a different row?

The published date totals reproduce on both sources. In Dominica (S01), **the current order beats the order of the two most recent earlier examples at five of six offsets**. Starting two rows later reverses that comparison. The current order scores above half and above the earlier median at all six offsets. The margin over the median at offset two is only 0.012 percentage points.

For each segment, start the first six-row block at the chosen offset and take disjoint groups of six from there. Keep earlier rows available for history. Two finished calls from different roles of equal click count start the comparison. Predict the role with the longer of those two calls will make the longer next call. Its target uses the first subsequent call of each role in the next four starts, allowing either order and any size. The prior controls compare the two roles' earlier same-size durations, using the median or most recent example. Ties within 2 ms receive half credit. Each date gets one vote.

| Rows skipped | Matched | Dates | Current rank | Gain over latest examples |
|---:|---:|---:|---:|---:|
| 0 (published) | 63 | 10 | 72.85% | +18.09 pp |
| 1 | 76 | 8 | 87.31% | +2.26 pp |
| 2 | 72 | 10 | 75.07% | −10.25 pp |
| 3 | 94 | 10 | 81.58% | +0.92 pp |
| 4 | 76 | 11 | 84.80% | +12.04 pp |
| 5 | 87 | 8 | 86.29% | +7.44 pp |
| Pooled within date | 468 | 11 | 78.63% | +3.60 pp |

The pooled gain over latest stays positive after omitting any one date (+1.81 to +5.96 points). The forecast openings overlap across offsets. These 468 cases cannot be treated as independent, and a single offset can change both case mix and date support.

## If a reply is missing

Some segments end before four further starts are observed. Score available outcomes from those short groups when both roles have a valid next call, keeping missing comparisons separate. The first line below still breaks segments at suspected duplicates. The second line instead uses whole files, which can contain multiple copies of a call.

| S01 | Matched openings | Observed outcomes | Observed gain over latest | Bounds including unknowns |
|---|---:|---:|---:|---:|
| Break at disputed rows | 626 | 495 | +2.97 pp | −5.83 to +9.14 pp |
| Whole files | 817 | 645 | +2.58 pp | −0.99 to +4.50 pp |

For each missing comparison we allowed either order or a tie, using the same outcome for both rules. These are conservative per-comparison limits. Some replies may never exist and overlapping openings may constrain one another. They are not confidence intervals. Even the adverse bound stays above half for raw accuracy and above zero for gain over the median in S01.

In May (S04), each disjoint offset yields just 3–7 matched forecasts, below the ten-case requirement. Pooling 28 overlapping openings on two dates gives 73.81% for current order. The transfer question stays open.

[Grouping plan](https://github.com/abarsegov/whales2human/blob/dd837a8e8523ba6a50f32800bef4e82113f00405/experiments/role-rank-plan.md) · [implementation](role_rank.py) · [full results](role-rank-output.txt)

## Is one current call enough?

A is the earlier role in the opening pair and B starts later. Update each role's latest earlier same-size example with its current call, one at a time. Keep the same next two role durations as the target. For these 468 overlapping S01 openings, always picking A scores 57.82% and always picking B scores 42.18%.

| Durations compared | Date-mean accuracy |
|---|---:|
| Earlier examples for both | 75.04% |
| Current A, earlier B | 75.95% |
| Earlier A, current B | 71.08% |
| Both current | 78.63% |

Using both beats updating only A by **2.68 points**, and only B by **7.56 points**. Each gain survives every single-date deletion (+2.17 to +3.00 and +5.46 to +9.31 points). Adding B to current A changes 66 predictions, helping 42, hurting 22 and tying on two. Adding A to current B changes 58, helping 44, hurting 12 and tying on two. For the first comparison five dates favor both, five tie and one favors updating only A.

The order of the updates matters. Updating B first hurts, but adding B after A helps. Averaging each role's change in accuracy over both update orders gives +4.24 points from A and −0.64 from B. Their sum is the +3.60 point gain above. At individual offsets, both loses to updating only A at offset two and to updating only B at offset three.

This is a forecast of **which role will be longer**, conditional on observing both outcomes. Each role could simply repeat its own tempo or call type. Nothing in these comparisons establishes that the other role heard the call or adjusted its own behavior.

[Second plan](https://github.com/abarsegov/whales2human/blob/d7d8926f0295e46fb18aee100c47cd9c2edd11be/experiments/role-update-plan.md) · [implementation](role_update.py) · [all scores](role-update-output.txt)

## Replay

Use the [S01 Dominica dialogues](https://github.com/DenisSergeevitch/whales2human/blob/5279294b8d096614c70dc90b78677f106b25bee1/SOURCES.md#s01-dominica-dialogues) and the 27 [S04 May workbooks](https://github.com/DenisSergeevitch/whales2human/blob/5279294b8d096614c70dc90b78677f106b25bee1/SOURCES.md#s04-may-recordings) in [this manifest](role-rank.sha256), taken from [#1389's input hashes](https://github.com/weals-theater/whales2human/blob/97d0f6848e4f63579c747a7a9cf51081228ed0c5/experiments/inputs.sha256). Credit Sharma et al., Gubnitsky et al., Project CETI and DSWP. No input data included.

With Python 3.12.14 and xlrd 2.0.2, keep the scripts and manifest together. Both check the hashes and original matched score totals for every date. The first checks an independent complete-block enumeration and the second scans backward for the prior examples.

```sh
python -I role_rank.py S01/sperm-whale-dialogues.csv S04
python -I role_update.py S01/sperm-whale-dialogues.csv S04
```
