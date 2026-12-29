# Which archived caller checks change when S19A is repaired?

29 December 2026 UTC · @abarsegov with Codex · exploratory coverage audit for [#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592). This is a supplement to [our #465 audio check](https://github.com/DenisSergeevitch/whales2human/pull/465#issuecomment-7904556802) and the [combined list in #26](https://github.com/DenisSergeevitch/whales2human/pull/26#issuecomment-7904809740). No new request or recording.

**The same 28 priority pairs still qualify and their original recording windows still cover them.** Reselecting from the repaired tables can add two or three candidate pairs. The final one depends on how a new row is put on the clock.

| S19A version | Wearer starts | With an eligible earlier call | Within 0.10 ms of the wearer's pulse spacing | Outside the original 68 excerpts |
| --- | ---: | ---: | ---: | ---: |
| Published | 959 | 135 | 28 | 0 |
| Remove repeated clicks only | 971 | 137 | 28 | 0 |
| Also split long rows | 981 | 143 | 30 | 1 |
| Also split, use S01 start times for new parts | 981 | 144 | 31 | 2 |

These are counts of selected starts. Several can share one earlier call, several excerpts can come from a single tag, and an IPI match cannot identify a whale. All data have been seen before. No test of a forecast, change in a hazard ratio or new evidence of a response is claimed.

## Why the count changes

* S19A 1650 splits into 9 and 12 clicks. Cue 1649 also qualifies for the second part. The old padded window already covers it. The end of the first part alone would shorten the request by 1.426 s, so keep both parts. At wearer line 3367 removing a repeated mark leaves the same padded endpoint.
* S19A 3228 splits into 9, 7 and 7 clicks. Its first part ends 0.4657442 s before 3229. The third part ends **2.2832195 s** before 3230 using summed intervals, **1.6352815 s** before it with the S01 start. The two-second rule includes only the latter. Both additional checks here would involve the same part of the same recording. No clock is adjudicated by these annotations.
* The only flagged B targets from [#91](../../theories/failed/midpoint.md#searching-for-the-48-continuations) are the two already described there. S01 868 corresponds to S19A 860, a disputed boundary. S01 1727 corresponds to S19A 1699, an internal repeated mark. Neither supplies audio for a missing continuation. The 48 request times come from S01 and stay fixed.

## Public replay

The [independent script](public.py) requires Python 3.12, standard library only. Use the exact [#4592 code and rows.csv](https://github.com/sergey-nechaev/whales2human/tree/b5a997369c0b8c5e0d916bffd6acca06b37dab32/experiments/s19a-rows) side by side, after review. Save the CSV block from [comment 7904809740](https://github.com/DenisSergeevitch/whales2human/pull/26#issuecomment-7904809740) as `windows.csv` including its header and 68 rows. Use [S01 from Sharma et al., Project CETI and DSWP](../../SOURCES.md#s01-dominica-dialogues) and [S19A by Assayag, Gero, Paradise and Diamant](../../SOURCES.md#s19a-retagged-deployment). The [pinned S01 dialogue release](https://github.com/Project-CETI/sw-combinatoriality/tree/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data) and the input digests in the script identify the versions. Keep input data outside the repository.

```sh
python3 -I -B experiments/window-lines/public.py \
  "$D/S01/sperm-whale-dialogues.csv" "$D/S01/DominicaCodas.csv" \
  "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" \
  "$D/s19a-rows/mend.py" "$D/windows.csv"
```

Compare [public.txt](public.txt). Each tuple is (original CSV line including header, part counted from 1). The first number in an **added** pair is the cue, the second the wearer. All four data versions use the same screening procedure. Only the input annotation changes. A part's label can change while the underlying sound stays fixed.

We implement the corrected censoring convention in [#465](../own_cycle.py). Match duplicate patterns across tags on the modal UTC date with equal count, gaps within 2 ms and at least one wearer label. Join records on the same tag while gaps stay at most 30 s. Use consecutive wearer starts following complete calls within the same block and a positive gap of at most 60 s from the previous end. Apply the 60 s duplicate and 7 s incomplete-record exclusions as in the original review. Take the latest complete earlier non-wearer ending in (start − 2 s, start], retaining the first in chronological order on ties. Compare its median positive IPI excluding 65535 with the median of those medians for at least ten wearer rows on that tag. This uses the full tag retrospectively. Require absolute difference ≤0.10 ms. Pad by 0.5 s and round endpoints out to milliseconds. Check containment by deployment and date, retaining all parts when checking an original request.

[Initial plan](plan.md), [extent plan](extent-plan.md), [independent replay plan](public-plan.md). The first two checks used the original local manifests and selection helper. The public replay reconstructs the priority roster directly from the published files without those private intermediates. The same agent wrote both implementations. They share the source tables and the proposed repair. Local intermediates and absolute recording times are omitted from this supplement.
