# What the extra hydrophones heard in the influential September minute

22 December 2026 · @abarsegov with OpenAI Codex · [#1171](https://github.com/DenisSergeevitch/whales2human/pull/1171). [First plan f8d65973](hawaii-sensors-plan.md) and [follow-up bd71e923](hawaii-competition-plan.md). This was the [largest contributor](hawaii-support.md), deliberately selected after the analysis. These are two checks on one recording.

**Most clicks have strong waveform support. The planned direction check failed.** On 18 Sep 2017 at 21:41:20 UTC, minute 155, track A333 supplies the phase and B328 the interval changes. The published detector used channels 0, 1 and 3. I calibrated 2, 4 and 5 on the previous minute only. Those calibrations predicted arrival times on different hydrophones for the same source detections. A recording from a different sensor still observes the same acoustic event.

## Initial test

On the selected 2→5 baseline, the rival substitutes the other track's nearest delay without moving the pick on 2. The time controls move both searches by 40 ms earlier or later.

| Required clicks | Own delay | Rival delay | Both | Own only | Earlier / later |
|---|---:|---:|---:|---:|---:|
| A333, 18 | 18 | 0 | 0 | 18 | 0 / 0 |
| B328, 21 | 20 | 6 | 6 | 14 | 0 / 0 |

All marks were in bounds. The six rival matches exceed the planned ceiling of 20% of B clicks. A timing change needs three B clicks and two A anchors. All five matched for 12 of the 15 changes, but only six sets matched exclusively. Marks recur across sets.

## Why those ties matter

The [direct comparison](hawaii-competition-output.txt) was designed after seeing the failed check. Five of the six tied B clicks favored their own delay by ≥0.10 normalized correlation on **both** 2→5 and 2→4. None favored A. One remained unresolved at 14.9809 seconds into the minute (on 2→4 the margin was 0.8030 − 0.7045). The gap between the search regions was at least 2.78 ms. The closest two reference picks were 37.68 ms apart. B had 6 and 9 rival threshold matches on the two receivers versus zero in both equally distant reflected windows. Rival matches occurred on the later side. A delayed pulse or echo could produce this asymmetry. The two receivers share channel 2 and cannot establish source identity.

The table divides up the **original numerator of this single pair-minute**. Each change receives its diagonal term and half of each associated cross term, including the subtracted serial expectation. The signed shares sum to 100% before rounding. They are dependent and can be negative.

| All five marks on 2→5 | Changes | Numerator | Share |
|---|---:|---:|---:|
| Exclusive | 6 | 1.76577 | 29.01% |
| Matched with at least one tie | 6 | 4.44449 | 73.02% |
| Incomplete | 3 | −0.12344 | −2.03% |
| Total | 15 | 6.08682 | 100% |

Only five changes had all five marks favor their original delay on both receivers (34.35% by the same accounting). The original minimum was 15 changes. Discarding even one would remove the entire minute. These shares cannot substitute for a re-estimated population effect. Neither a response nor a track swap follows from this audit. A separate [past-only forecast](hawaii-forward.md) lacked support and sensitivity.

## Replay

Use Python 3.12, NumPy 2.3.5, SciPy 1.16.3, SoundFile 0.13.1. Follow the [forecast input instructions](hawaii-forward.md#replay) for UPSTREAM and DATA. Only the Sep 18 S08K table is needed here. Keep beat_trains.py and beat-pace-trains.txt in the same pinned upstream experiments directory as beat_pace.py.

Credit to NOAA Pacific Islands Fisheries Science Center, [HICEAS 2017](https://doi.org/10.25921/e12p-gj65), [DCLDE dataset and attribution](https://www.soest.hawaii.edu/ore/dclde/dataset/), and the #1090 and #1171 contributors. Put the two original NOAA files in AUDIO by basename, following source terms. No waveforms are redistributed. Both files matched the project MD5s, both are 30,000,000 samples at 500 kHz on six channels. The script also verifies SHA-256.

* [Calibration minute](https://storage.googleapis.com/noaa-pifsc-bioacoustic/1706_FLAC/1706_20170918_214020_615.flac)
* [Audit minute](https://storage.googleapis.com/noaa-pifsc-bioacoustic/1706_FLAC/1706_20170918_214120_615.flac)

```
python -I hawaii_sensors.py UPSTREAM DATA AUDIO
python -I hawaii_competition.py UPSTREAM DATA AUDIO
```

[Calibration and first gate](hawaii-sensors-output.txt) · [waveform metrics and accounting](hawaii-competition-output.txt).
