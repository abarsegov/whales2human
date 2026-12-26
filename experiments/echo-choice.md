# When does pulse spacing pick out just one echo?

26 December 2026 · [Plan before retrieval](https://github.com/abarsegov/whales2human/blob/6553505cc67e8e28afa5944739420b44062ae23e/experiments/echo-choice-plan.md) · [Source report by @rskvazh](https://github.com/rskvazh/whales2human/blob/0a47be2bfefbf25bd303df5130188fa084e73670/discoveries/dual-viewpoint-ipi.md) · [#3412](https://github.com/DenisSergeevitch/whales2human/pull/3412)

**The original agreement reproduces. A matching interval often leaves several tracks to choose from.** In the same-file test, the designated echo was clear for 111 queries. Its pulse spacing fit in 96 of them. In **86 of those 96** at least one other echo fit too. Within five-minute blocks, 32 of 41 fits had a rival.

This is a test of retrieving a **track row** with one feature. An animal can produce several tracks. Candidate tracks may occur at different times. A competing match is not evidence of a second whale. The arrival-time tracker has information deliberately withheld here. These results cannot estimate its error rate, identify a caller or establish an effect on a listener.

## What was held fixed

Reused the [full table](https://raw.githubusercontent.com/rskvazh/whales2human/0a47be2bfefbf25bd303df5130188fa084e73670/experiments/dual-viewpoint-ipi/full-tracks.tsv) after seeing the report and its within-file permutation tests. This is an exploratory use of existing measurements. The SHA-256, row keys and filename-to-file-hash mapping were checked. There are 561 distinct tracker keys in 122 files with tracks. No raw audio was reprocessed.

**EC-01.** With the two halves already paired, choose the higher minimum peak quality across D1–E2 and E1–D2. D denotes direct path, E echo, and 1 and 2 the two halves of a track. Require quality ≥2 for both, favor D1–E2 on a tie and score within 0.15 ms inclusively. Atlantic 129/154 of 401 raw tracks and Pacific 43/50 of 160 reproduce exactly. No selected pair lies exactly at 0.15 ms. Decimal and floating-point results agree.

**EC-02.** A search cannot choose its query using the quality of the correct answer. Fix D1, screen each E2 independently and keep every group containing two or more usable echoes. Require the same quality and tolerance as before. A qualifying direct half can lack its own qualifying echo. Only one in-range candidate leads to an assignment. The same-file pool uses the file hash, the five-minute pool adds the block index. No timing, amplitude or estimated delay enters the decision.

| Scope | Ocean | Files | Queries | Own E2 clear | Own E2 fits | Unique right | Unique wrong | Multiple | No fit |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| File | Atlantic | 40 | 164 | 88 | 75 | 7 | 16 | 115 | 26 |
| File | Pacific | 11 | 37 | 23 | 21 | 3 | 5 | 26 | 3 |
| Block | Atlantic | 20 | 44 | 38 | 33 | 7 | 2 | 31 | 4 |
| Block | Pacific | 5 | 8 | 8 | 8 | 2 | 0 | 6 | 0 |

Of 401 Atlantic and 160 Pacific rows, 183 and 60 passed the D1 screen. Pools with zero or one E2 then removed 19 and 23 queries at file scope, 139 and 52 at block scope. These populations overlap. Do not add scopes together. Same-file precision among unique assignments was 7/23 and 3/8. Within blocks it was 7/9 and 2/2, the latter based on only eight eligible queries.

**EC-03.** Remove each query's own echo when present. Keep all originally eligible queries, even if just one candidate remains. This tests whether the rule can abstain when the intended track is unavailable. The last column restricts this challenge to cases where the target was originally present. The random reference permutes all echo slots within a pool, retaining low-quality slots too. For a unique acceptance the exact probability of recovering the row is one divided by the number of rows in that pool. Equal-file results average query fractions within each file and then weight contributing files equally.

| Scope | Ocean | Correct per query | Random | Equal-file correct | Equal-file random | Unique rival after removal | Among originally present |
|---|---|---:|---:|---:|---:|---:|---:|
| File | Atlantic | 4.27% | 1.87% | 4.38% | 2.20% | 31/164 | 16/88 |
| File | Pacific | 8.11% | 2.92% | 7.88% | 4.70% | 7/37 | 3/23 |
| Block | Atlantic | 15.91% | 7.39% | 22.50% | 9.58% | 21/44 | 21/38 |
| Block | Pacific | 25.00% | 12.50% | 30.00% | 15.00% | 6/8 | 6/8 |

**EC-04.** Every primary panel beats the descriptive equal-file random reference. None passes the joint operational screen of ≥20 queries across ≥5 files, ≥50% uniquely correct per query, ≥90% precision, ≤10% unique rivals after removal and positive equal-file gain. The Pacific block panel is underpowered for this screen. Leaving out deployment `mbarc_lmr_ps08-ps1` drops Pacific file retrieval to 0/22 and its equal-file difference to −5 percentage points. Omitting each Atlantic deployment gives 2.67% to 5.62% file retrieval. Reversing halves to D2–E1 gives 8/173 and 1/46 unique correct file results, 8/61 and 2/8 within blocks. The latter Pacific subset comes from one deployment. All deletions appear in the replay.

Independent implementations matched on all eight panels, including controls for missing echoes, ties between candidates and the inclusive boundary. The random comparison is descriptive. Tracks and files may share animals and acoustic conditions. Stronger evidence on caller identity would require simultaneous, independently localized sources, known missing targets and evaluation on separate encounters.

## Replay

Python 3.12.14, standard library. From this directory, download the single pinned TSV with the first command or omit `--fetch` if it is already present. Assertions must be enabled.

```sh
python -I echo_table.py full-tracks.tsv --fetch
python -I echo_choice.py retrieve full-tracks.tsv
python -I echo_choice.py remove full-tracks.tsv
python -I echo_choice.py screen full-tracks.tsv
python -I echo_verify.py full-tracks.tsv
```

Credit to @rskvazh for the [measurements, archive provenance and original tracking method](https://github.com/rskvazh/whales2human/tree/0a47be2bfefbf25bd303df5130188fa084e73670/experiments/dual-viewpoint-ipi) from NOAA NCEI HARP recordings. This analysis redistributes no recordings or input rows.
