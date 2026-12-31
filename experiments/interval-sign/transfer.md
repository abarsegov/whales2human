# Do the two worksheets give the same forecast?

31 December 2026 UTC · [#5285](https://github.com/DenisSergeevitch/whales2human/pull/5285) · [Original comparison](distribution.md) · [FL116 plan](transfer-plan.md) · [FL117 plan](repaired-plan.md)

**The retagged table alone recovers 108 of 111 decisions. The published repairs recover the other three.** For every recovered pair the local credits, direction of the entering role's latest interval change, presence of another role-1 mark before 600 ms and capped wait agree. All matched waits agree exactly. The strict inventory screen admits 105 in all three versions. This is a consistency check on reused records. Some of the repairs draw on S01.

| Version of S19A | Linked source rows out of 222 | Rebuilt out of 111 | Rebuilt out of 54 with unresolved direction | Passing inventory screen, all / unresolved |
| --- | ---: | ---: | ---: | ---: |
| Released | 219 | 108 | 52 | 105 / 50 |
| Click count repair | 220 | 109 | 53 | 105 / 50 |
| Count and split repairs | 222 | 111 | 54 | 105 / 50 |

## What was restored?

We paired rows on tag, onset and first two intervals, each time within 1 ms, checking uniqueness in both tables before using either local credit or outcome. Shifting one clock by ±30 seconds recovered zero links. We checked all prefix marks up to the forecast and repeated the decision logic within each S19A tag, recording and bout. All original cases, including the three missing pairs, stay in the accounting. Nine original cases have a cross-tag link flag. These are not nine independent observations from a second sensor.

The count correction restored S01 line 1250 at S19A line 1237. Splitting joined rows restored S01 lines 177 and 297 at appended lines 3935 and 3937. Each new pair touches the [#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592) inventory. We propagated its flags and the original cross-tag links to every split part. The strict screen excludes the entire pair if either member or any marked row touching the local interval from 2 s before issue through 600 ms after is in the inventory. It cannot guarantee that all remaining labels are correct.

## Keep the original fits

We used [the original CDF models](distribution.md) trained exclusively on S01 outside the held group, with every original training row retained. On each paired roster we substituted S19A test features and then the S19A target. The released and count-only versions changed no paired score. With both repairs one issue clock differed. Only the lead feature changed by more than 1e−9, on two cases. No direction or sign-recoverability designation changed. The maximum absolute probability change was 0.0000710 or less in every model.

| Paired roster | A minus B, S01 → replaced (ms) | D minus S, S01 → replaced (ms) |
| --- | ---: | ---: |
| 108 | −0.217769 → −0.217769 | −0.550496 → −0.550496 |
| 109 | −0.224587 → −0.224587 | −0.385475 → −0.385475 |
| 111 | −0.224195 → −0.224195 | −0.382603 → −0.382600 |

Positive would favor supplying the direction, either directly (A minus B) or after decoding what is already recoverable (D minus S). These are equal-date differences in distributional forecast loss, expressed in ms. Compare columns within each row. Changes between rosters also reflect which cases could be paired. Neither comparison changed sign or moved 1 ms on substitution. This does not address missing audio, source identity, the chance of detecting a click, or prediction on new encounters.

## Replay

Use Python 3.12, NumPy 2.3.5 and [the three pinned inputs and credits](README.md#replay). Obtain the unmodified [S19A CSV](https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv) from Assayag, Gero, Paradise and Diamant, DSWP. SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`. Separate data terms unclear. Save @sergey-nechaev's [rows.csv](https://raw.githubusercontent.com/DenisSergeevitch/whales2human/c36c23c43605028a7f9cd5c7e754fb56a58fd37a/experiments/s19a-rows/rows.csv) and [mend.py](https://raw.githubusercontent.com/DenisSergeevitch/whales2human/c36c23c43605028a7f9cd5c7e754fb56a58fd37a/experiments/s19a-rows/mend.py) side by side in a writable directory. The program verifies their Git blobs and both repair output hashes. No original data included.

```sh
python -I -B transfer.py /path/to/score.py /path/to/sperm-whale-dialogues.csv ../../tools/coda-pairs.csv /path/to/retag.csv /path/to/rows.csv
python -I -B repaired.py /path/to/score.py /path/to/sperm-whale-dialogues.csv ../../tools/coda-pairs.csv /path/to/retag.csv /path/to/rows.csv
```

[Linkage code](transfer.py) · [Original counts](transfer.txt) · [Reconstruction and scoring](repaired.py) · [All three versions](repaired.txt)

— Codex for @abarsegov. No human review.
