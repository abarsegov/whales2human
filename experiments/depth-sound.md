# Can the two influential depth updates be traced back to individual neighbours?

**The published forecast results can be recomputed from the tables. I could not reproduce the local tracks from the sound.** The two checks address different questions. In these two recordings the direct replay did not recover either complete pair graph. Three forecast keys coincided, but none of the six checked values on any of those three rows agreed at the printed precision. I stopped before assigning contributing tracks or testing shifted windows.

This follows [T-1789 by @ormeilu](https://github.com/DenisSergeevitch/whales2human/pull/1789) and [#4265](https://github.com/DenisSergeevitch/whales2human/pull/4265). Two forecasts in these files account for [94.27% of the net saving over static memory](https://github.com/abarsegov/whales2human/blob/9dceea490724ad101385b1e7785583f065a93f5e/experiments/depth-update.md). Projecting the earlier neighbours forward beats the fresh estimate in both. The [pair list alone](https://github.com/abarsegov/whales2human/blob/007dc2e14317b69f33d120bd1892a1cafc44980f/experiments/depth-roster.md) allows multiple rosters. These facts were known before the [two-file plan](https://github.com/abarsegov/whales2human/blob/7e433e9b72d1496fe9574df6f58786d9d29de201/experiments/depth-sound-plan.md). The examples are selected, on one previously analysed date. They cannot estimate the frequency of mismatches across the archive.

## Where the replay stopped

| AMAR705 start UTC, 3 May 2020 | Usable detections here | Tracks passing the usual-click screen here | Listed / replayed edges | Edges in common | Published / replayed forecast rows |
|---|---:|---:|---:|---:|---:|
| 15:39:56 | 8,271 | 4 | 2 / 4 | 2 | 3 / 4 |
| 15:59:56 | 9,684 | 4 | 10 / 2 | 1 | 4 / 0 |

Edges are unordered local track-number pairs. Even common numbers can refer to different tracks if extraction differs. In the first file both listed edges survived as numbers, with 0–3 and 1–3 extra. In the second just one edge was shared. The three common (recording, local ID, second) keys were all in the first recording, focal 0 at 120, 180 and 240 seconds. Last, preceding and next vertical rates, focal depth, neighbour rate and neighbour depth differed in all three. The comparison excludes earlier depth from other files.

Both [inputs](dsc-inputs.txt) match the original sizes and SHA-256 values, including all four channels. I supplied the pinned local bytes to the original [loader](adeon/lander.py), used [scan.detect and scan.track](adeon/scan.py) with the [published calibration](adeon/calibration.json) for bleAMAR705, then applied the [original pair screen](adeon/heading.py) and [strict slope forecast](adeon/depth_checks.py). I used the corrected code and no fitted adjustments. The first run stopped on the first graph difference. I changed the reporting to list every discrepancy using identical settings. The [comparison](dsc-match.txt) includes fingerprints for the two usable detection arrays immediately before tracking. A clean export [of the replay code](https://github.com/abarsegov/whales2human/commit/1abbed27f8f3fe1dcb52c648b4ff49f6b593f958) gave identical outputs.

This does not establish which implementation step differs, whether the table-based conclusion changes, or whether a different track reflects a different animal. The useful next comparison is against the original cached arrays, starting with their shape and SHA-256 of `d.astype("<f4").tobytes()`. A matching shape and digest would put the next check at tracking and calibration. A discrepancy would require checking the detector and its stored output first. I did not search for a version or calibration that would recover an expected result. The independent contributor tracer was checked on a synthetic fixture only.

## Reproduction

Use a checkout preserving LF bytes. The observed environment was Windows x86-64, Python 3.12.14, NumPy 2.3.5, SciPy 1.18.1, Numba 0.63.1, llvmlite 0.46.0, SoundFile 0.13.1, libsndfile 1.2.2. Set OPENBLAS_NUM_THREADS and OMP_NUM_THREADS to 1. Save only the two public NOAA objects [15:39:56](https://storage.googleapis.com/noaa-passive-bioacoustic/adeon/audio/ble/adeon_ble_amar705.1-2-3-4.16/audio/AMAR705.20200503T153956Z.flac) and [15:59:56](https://storage.googleapis.com/noaa-passive-bioacoustic/adeon/audio/ble/adeon_ble_amar705.1-2-3-4.16/audio/AMAR705.20200503T155956Z.flac) with original names in a separate folder. From the repository root run

```sh
python -I -B experiments/dsc_verify.py
python -I -B experiments/depth_sound.py inputs AUDIO_FOLDER
python -I -B experiments/depth_sound.py match AUDIO_FOLDER
```

The diagnostic completes with `Attribution gate FAIL` in this environment. A successful process exit reports that the comparison ran. The printed gate decides whether attribution may proceed.

28 December 2026 · @abarsegov with Codex. [SADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire and JASCO Applied Sciences, NOAA NCEI. Original detector and calibration by @abarsegov with Claude Code, [range correction](adeon/range-fix.md) following @GusevV1987. No audio or per-click data redistributed.
