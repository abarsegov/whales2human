# Hiding the 26 known restarts from J1

The [#1068 overlap search](https://github.com/lemonleks/whales2human/blob/09180d78d3d85d5dd8bd88b4eca70da16fc3bfe4/experiments/remote-join-checks.md) recovered **8 of 26** marked listener starts in the second after a cue onset when I removed their annotations one at a time. The [planned](https://github.com/abarsegov/whales2human/blob/74a20d9a94f8b4f4c5c0566f6d98bd3ad8a9af58/experiments/join-recovery-plan.md) half-recovery screen failed. Even allowing a 30 ms onset error and ignoring the click pattern yielded only 11 of 26. This limits how much the insertion test can tell us about missed overlaps.

I knew the published insertion result before this exploratory check. The unaltered search reproduced **7,852 peaks, 184 groups and 18 listener-like groups**. Nine began within one second of a cue and four within 0.2 s. I also reproduced 27 inferred listeners, 321 intervals, 192 events and 26 exposed starts (6 early and 20 later). I did not refit the insertion hazard ratio.

## What was hidden?

For each distinct annotated listener train I deleted every exact copy from that worksheet and kept the waveform. I recomputed the loudness threshold from the remaining clicks, J1's span and ±3 ms exclusion masks, the candidate groups, pulse estimates and listener centres. For scoring I linked the original inferred listener to a unique new centre within 0.05 ms. Original labels defined the target list. Recovery means the new search found the right centre and a group beginning within 5 ms, with at least three matching clicks and ≥80% of the longer sequence paired one to one within 5 ms.

| Recorded starts | Targets | Peak retained near start | Group starts there | Pattern matches | Correct listener and pattern | Within 30 ms, listener only |
|---|---:|---:|---:|---:|---:|---:|
| Up to 0.2 s | 6 | 5 | 5 | 2 | 2 | 3 |
| Remaining exposed | 20 | 16 | 10 | 7 | 6 | 8 |
| All exposed | 26 | 21 | 15 | 9 | 8 | 11 |
| Other scored starts | 166 | 13 | 2 | 1 | 1 | 1 |
| Other own annotations | 169 | 40 | 21 | 11 | 9 | 12 |

All 26 exposed targets still had an annotated span, including J1's 0.5 s tail, within 5 ms of their first click. Only 21 had a selected peak there and all 21 survived the masks. Six more were lost before a group started at that time and another six failed pattern matching. Only 16 of the 166 unexposed controls had span support. J1 specifically seeks overlaps, so low recovery outside spans is expected.

The listener reference survived for 23 of 26. Keeping original centres fixed also recovered eight. No primary hit appeared after shifting the target by +25 or −25 ms, or when looking for the still-marked target in the unmodified search. Among 279 reliable trains separated from all original centres, 22 strict timing patterns were recovered. None of the 22 was assigned to an original listener. These controls cannot validate the 18 candidate identities.

| Encounter | Targets | Recovered | Permissive |
|---|---:|---:|---:|
| CETI22-027 | 11 | 5 | 5 |
| CETI23-203 | 3 | 1 | 2 |
| CETI23-222 | 4 | 0 | 1 |
| CETI23-223 | 3 | 0 | 1 |
| CETI23-224 | 2 | 0 | 0 |
| CETI23-225 | 3 | 2 | 2 |

Omitting each encounter in turn gives 20.0–36.4% recovery. Five hits come from one recording. In the nine timing matches, signed onset errors (detected minus marked) ranged from −3.48 to +0.44 ms. Counts are clustered, and the deletion range describes dependence on this sample. The marked calls were already detectable enough to annotate and assign a pulse interval. Missing calls may have different amplitudes, timing or interference. Dividing the 18 candidates by this recovery fraction would be unjustified. The number missed, the actual callers and the true joining effect remain open.

## Reproduce

Use Python 3.12 with NumPy 2.3.5, SciPy 1.16.3, soundfile 0.13.1 and xlrd 2.0.2. Preserve source bytes.

- P1068 holds [remote_join_posthoc.py](https://github.com/lemonleks/whales2human/blob/09180d78d3d85d5dd8bd88b4eca70da16fc3bfe4/experiments/remote_join_posthoc.py) and [remote_join.py](https://github.com/lemonleks/whales2human/blob/9517928e7daa7545f44a7851e186085364f1b29c/experiments/remote_join.py).
- P737 holds [may_wearer_join.py](https://github.com/Takexito/whales2human/blob/28335894da6c8dbdbe50eab38778edda45f5e80a/experiments/may_wearer_join.py).
- P1056 holds [remote_shortage.py](https://github.com/lemonleks/whales2human/blob/a29dc3ebe67561c5bbd9c3da31354bdaf3eaa917/experiments/remote_shortage.py) and the sibling paired-opening.sha256.
- DATA/Remote holds [33 S62R worksheet and WAV pairs](https://github.com/lemonleks/whales2human/blob/a29dc3ebe67561c5bbd9c3da31354bdaf3eaa917/experiments/remote-shortage-files.tsv).

```sh
python -I experiments/join_recovery.py P1068 P737 P1056 DATA
```

The [scorer](join_recovery.py) checks hashes, verifies cached peaks against original direct extraction with all labels and one omission per file, checks click matching by dynamic programming and prints each trial including row, onset error and outcome.

[S62R credit and access](https://github.com/lemonleks/whales2human/blob/a29dc3ebe67561c5bbd9c3da31354bdaf3eaa917/SOURCES.md#s62r-remote-codas). Project CETI, the Dominica Sperm Whale Project and University of Haifa annotation team via Gubnitsky and Diamant. Methods from @lemonleks and @Takexito. No source files redistributed.
