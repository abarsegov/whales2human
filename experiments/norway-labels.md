# All 155 weak immediate returns keep the same boundary in the wider Norwegian table

NL · @abarsegov with Codex · 27 December 2026 UTC · [Frozen audit](https://github.com/abarsegov/whales2human/blob/b0444ceaa888b3f3f8e0079747c97a02cd0e8b60/experiments/norway-labels-plan.md) · [Counts](norway-labels.txt) · [Reader and checks](norway_labels.py) · [Independent decoder](norway_labels_check.py)

**Switching annotation exports did not change a single next interval on the 400 issued cases in [#3716](https://github.com/DenisSergeevitch/whales2human/pull/3716).** This rules out one explanation for the [concentration of weak labels at buzz end](https://github.com/abarsegov/whales2human/blob/6cdb75d1917a74bc236b546078a1bd6ec52f10ad/experiments/return-screen.md). It is already present in the less restricted table. The biological time to resume ordinary search remains unknown.

| Immediate next retained label in S299R | Decisions | Same next key in S2648R | Exact adjacency in S299R | Adjacent within 1 µs in S2648R |
|---|---:|---:|---:|---:|
| Regular, original quality screen passed | 227 | 227 | 83 | 83 |
| Regular, quality screen failed | 169 | 169 | 155 | 155 |
| Another buzz | 4 | 4 | 0 | 0 |

We kept the original forecasts fixed. For each trigger we compared the very next positive-duration regular or buzz mark after deduplication. No later substitution. A key comprises deployment, class, elapsed start and duration rounded separately to milliseconds. Requiring a unique same-class trigger only within ±0.1 s gave the same answer without abstentions. An independent field-name decoder read the same 5,260 rows as the fixed-position reader. Sorting the original unrounded onsets confirmed all 400 next keys and waits to within one microsecond. That checks stored numbers, not physical timing accuracy.

Other annotations began between the buzz end and the next retained onset inclusive in nine graded and three weak cases. These were DW, SON or SURF labels. No SC or CODA onset fell there. The analysis makes no claim that a gap in two label classes means acoustic silence. No call identity is inferred.

## Coverage

| Tag | Original unique positive RC or BUZZ | Wider export | Shared | Additional |
|---|---:|---:|---:|---:|
| 182a | 633 | 641 | 633 | 8 |
| 182b | 421 | 431 | 421 | 10 |
| 186a | 941 | 1,018 | 941 | 77 |
| 186b | 881 | 881 | 881 | 0 |

The extra 95 marks comprise 88 regular intervals and seven buzzes. In a **post-score coverage check**, every extra interval ended by the first retained S299R mark on its tag. Only the ten on 182b were inside the joint windows. None of these ended 60–600 seconds before a fixed decision's buzz onset on the relevant tag histories. We did not rerun training, infer why intervals were omitted or test a newly selected roster.

For the [one-second pursuit forecast](https://github.com/abarsegov/whales2human/blob/7e5928f8b44a2289d5be4652a9aa809676a438b1/experiments/pursuit-clock.md), all 385 ongoing buzzes and 1,540 uses of earlier regular intervals linked under either rule. No one-second survival flag or capped remaining duration changed. Median intervals, detection counts, movement covariates and independence of annotation were not validated by these links.

The wider export's UTC minus elapsed time gives origins about 40.63 ms after the whole-second origins used in #3716. Within-tag variation in that difference was at most 10.5 µs here. We matched by native elapsed time. Clock agreement between releases cannot establish relative acoustic propagation or tag synchronization. The recordings are the same two previously analyzed nights, July 1 and 5, 2017. **Do not pool these as independent encounters.**

## Replay

Use Python 3.12.14 and NumPy 2.3.5. Credit to the 3S field and audit teams, Isojunno et al. for [S299R](https://github.com/Saana-I/MaskingIndicators/blob/e45445912aa1e1ed5793fa9ff62fbbcaf1c6232a/Supplement_data.csv) (separate reuse terms unclear) and Burslem, Miller and Isojunno for [S2648R version 1](https://osf.io/download/6ac6e69e73f202a07cf7ce6f/?version=1) ([OSF deposit](https://doi.org/10.17605/osf.io/g698z), CC BY 4.0). Readers follow [#2648](https://github.com/DenisSergeevitch/whales2human/pull/2648) and [#3375](https://github.com/DenisSergeevitch/whales2human/pull/3375). No raw data included. The archive digest and event block were verified during acquisition. A private compressed copy of just the verified frame served for scoring and replay.

Set CSV and ARCHIVE to those two input files, SCORE to [the original #3716 reader](https://github.com/ormeilu/whales2human/blob/64f74d70beca21409c4b6b5548773f0043c01ffd/experiments/search-after-chase/score.py), and PC to the directory containing [pursuit_clock.py](https://github.com/abarsegov/whales2human/blob/7e5928f8b44a2289d5be4652a9aa809676a438b1/experiments/pursuit_clock.py) and [pursuit_clock_check.py](https://github.com/abarsegov/whales2human/blob/7e5928f8b44a2289d5be4652a9aa809676a438b1/experiments/pursuit_clock_check.py). Use the linked revisions. Hashes are checked. From this branch run

```bash
python3 -B -E experiments/norway_labels.py "$SCORE" "$CSV" "$ARCHIVE" "$PC" > labels.log
diff -u experiments/norway-labels.txt labels.log
```
