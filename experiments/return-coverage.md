# All six May return windows fit in the original recordings

27 December 2026 UTC · @abarsegov with Codex · source and lead-time check for [T-3679](https://github.com/DenisSergeevitch/whales2human/pull/3679). [Plan before reading the times](https://github.com/abarsegov/whales2human/blob/9a519e5d0a98e3e7f079bb59915e21ef47b102b9/experiments/return-coverage-plan.md) · [code](return_coverage.py) · [aggregate output](return-coverage.txt)

**The file continues through the entire ten seconds after the only late cue, sw143a clip 5 row 8.** There is no listed start of the other role in that window. A file ending early cannot explain this absence. A missed annotation remains possible. [T-1647](https://github.com/DenisSergeevitch/whales2human/pull/1647) found missing series in these May worksheets.

## Could the next start have been seen?

I took @dKosarevsky's [six specified cues](https://github.com/dKosarevsky/whales2human/blob/7e2ac8b564749a931f362240666684d600555e77/theories/current/steady-jazz.md) as given. For each I checked the earlier pace, direction of the deviation and first later opposite-role start within ten seconds from the original worksheets. Five early cues had listed returns. The single late cue had none. These roles can pool animals.

Every ten-second window was covered even using the final sample time as the end. All marks in the five sheets fell within the corresponding audio. Decoding the entire files gave the sample counts in the metadata, 60 kHz mono throughout. No window had two consecutive zero-valued samples. The planned gross-dropout check would have flagged a run of 6,000. This check cannot rule out subtler recording problems or masking.

## How much time was left?

The forecasts in T-3679 are anchored at the start of A's call. If an analyst waited until more clicks were available, the following margins would remain before the first marked return of B. Times are in seconds.

| Clip and original rows | After A's second click | After A's last click | After latest click of cue and histories |
|---|---:|---:|---:|
| 140b 11 · 27 → 30 | 4.180 | 3.371 | 3.371 |
| 140b 12 · 10 → 11 | 0.548 | 0.315 | 0.315 |
| 140b 12 · 11 → 13 | 3.122 | 2.876 | 2.876 |
| 140b 25 · 8 → 9 | 2.814 | 2.449 | 2.449 |
| 143a 7 · 38 → 41 | 3.938 | 3.044 | 3.044 |

All five observed returns were at least 250 ms after the latest input mark. These are optimistic margins. Recognizing an ending, obtaining roles and checking the whole-file flags can require further information. One row in clip 12 figures in two trials. These cases do not establish live feasibility, separate callers or a response. No forecast was refitted and no missing return imputed.

## Reproduce

Use the five original [S04](../SOURCES.md#s04-may-recordings) workbook/audio pairs under `$D/S04`. Filenames and SHA-256 pins in the code come from [worksheet hashes](inputs.sha256) and [audio hashes](may-audio.sha256). Credit to [Gubnitsky and colleagues](https://doi.org/10.1038/s41598-025-97009-z), Project CETI and the Dominica Sperm Whale Project's recording and annotation teams. Source records and audio are not included.

Python 3.10.10, xlrd 2.0.2 and FFmpeg 6.0 with ffprobe on PATH.

```sh
python -B experiments/return_coverage.py "$D"
```

Synthetic checks cover a ten-second endpoint at the file boundary, one sample before it and between the final sample and the boundary. A separate local calculation using the FLAC stream header and libsndfile to decode agreed on coverage, dropout classification and the timing margins. A clean export of [abb125a2](https://github.com/abarsegov/whales2human/commit/abb125a278459f24c831875feb670ca695881777) reproduced all 16 lines after normalizing whitespace at line endings.
