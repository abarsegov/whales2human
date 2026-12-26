# Holding tag identity fixed in moved-voice controls

26 December 2026 · @abarsegov with OpenAI Codex · [PR #3587](https://github.com/DenisSergeevitch/whales2human/pull/3587) · [plan](voice-metadata-plan.md)

**Copy `Name` along with `Tag` when a coda changes recordings.** In the published S19A table each of the 23 tags has exactly one nonempty Name across all its rows. There are 16 names, five on multiple tags. One tag has no focal row. The mapping still holds there. This field labels the deployment's wearer even on nonfocal rows. It cannot identify the caller on those rows.

In [the original rendering loop](https://github.com/sergey-nechaev/whales2human/blob/c055c6e07170fcd08753ba6efdd6dd66f40c9f5a/tools/no_answer.py#L245-L252), the destination supplies Tag, REC, Bout, Unit, UnitNum, Date and TagOnTime. Name stays with the donor. Matching by the unique codaNUM2018 field confirmed that every Name still equals its donor value in the unmodified renders.

## Sixty checks on separate seeds

I generated S19A and S01 jointly using seeds 10001 through 10020 for each world, separate from the proposed screen and decision seeds. The rows and animals are reused. These are software checks, with no new biological observations. The table gives minimum / median / maximum across 20 renders. A single value means the count was constant.

| World | Rows with wrong destination Name out of 3,933 | Tags showing multiple names out of 23 | Explicit opposite-side pairs touching a mismatch | Total explicit pairs | Extra Tag and Name combinations |
|---|---:|---:|---:|---:|---:|
| turned | 0 | 0 | 0 | 1532 / 1558 / 1574 | 0 |
| family | 505 / 577 / 638 | 16 / 17 / 17 | 284 / 330.5 / 374 | 1370 / 1441 / 1481 | 27 / 30 / 33 |
| all | 1850 / 1902.5 / 2089 | 22 | 1066 / 1140 / 1223 | 1402 / 1452.5 / 1558 | 121 / 129 / 135 |

No mismatch involved a focal row. Each explicit pair was counted once using the pointer in the column named by pair_category and checking the target row and both focal flags. For example, family seed 10001 gave 622 mismatches in total, with 363 of 1,446 pairs touching one. A pair touching a mismatched cell still has unchanged click times and intervals after the repair.

## Scope of the fix

In the in-memory copy I changed one line.

```diff
-            for name in ("Tag", "REC", "Bout", "Unit", "UnitNum", "Date", "TagOnTime"):
+            for name in ("Tag", "REC", "Bout", "Unit", "UnitNum", "Date", "TagOnTime", "Name"):
```

This restored the source mapping in every paired render. Exactly the contradictory Name cells changed. Row order, all other fields and all S01 rows matched. Both versions gave byte-identical published inputs in mode none.

Two examples show why the distinction can matter. In the proposed archive revision, [after_review.py](https://github.com/DenisSergeevitch/whales2human/blob/bd0fae90772fff66ca955740cedc45b7b5ca9f1c/experiments/largest-hidden-effect/after_review.py#L31-L42) joins all names for a tag and [uses that label to group by animal](https://github.com/DenisSergeevitch/whales2human/blob/bd0fae90772fff66ca955740cedc45b7b5ca9f1c/experiments/largest-hidden-effect/after_review.py#L71-L75). [clock.py](https://github.com/DenisSergeevitch/whales2human/blob/bd0fae90772fff66ca955740cedc45b7b5ca9f1c/experiments/labels-use/clock.py#L9-L12) takes the last Name seen on each tag, outside any focal filter. These are source examples. I did not determine inclusion in the scoring list or run these commands. No change in a p-value, interval, decision or rate of false positives has been established. A reader using only focal names or ignoring Name is unaffected by this specific one-field change.

## Reproduce

[Pre-draw plan](voice-metadata-plan.md) · [audit](voice_metadata.py) · [all counts](voice-metadata.txt) · Python standard library. The script verifies the generator digest after LF normalization. Both data sets are checked by the generator before use. From this revision of the fork, set TABLE to the original [S19A](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv) file by Assayag, Gero, Paradise and Diamant with the Dominica Sperm Whale Project. Set DIALOGUES to the original [S01](https://github.com/DenisSergeevitch/whales2human/blob/bd0fae90772fff66ca955740cedc45b7b5ca9f1c/SOURCES.md#s01-dominica-dialogues) file `sperm-whale-dialogues.csv` by Sharma et al., Project CETI and DSWP.

```sh
set -eu
P=$(mktemp -d)
git fetch https://github.com/DenisSergeevitch/whales2human.git refs/pull/3587/head
rev=c055c6e07170fcd08753ba6efdd6dd66f40c9f5a
git show "$rev:tools/no_answer.py" > "$P/no_answer.py"
python -IB experiments/voice_metadata.py all "$P/no_answer.py" "$TABLE" "$DIALOGUES" > "$P/replay.txt"
diff -u experiments/voice-metadata.txt "$P/replay.txt"
```

The script renders the exact same moves twice, first with the published function, then with a copy in memory that also takes Name from the destination. It compares S01, every other cell and the order of rows. A separate count rereads the emitted CSV and checks the set of allowed (Tag, Name) pairs independent of row order and coda identifiers. A fresh archive replay matched every line of the counts. The audit distributes aggregate counts only.
