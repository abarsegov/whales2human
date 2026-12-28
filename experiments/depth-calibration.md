# From the sound, one May update kept its neighbour and the other changed the entire group

**Both files now reproduce.** The depth-specific calibration released after the [failed first attempt](depth-sound.md) recovers all 12 listed edges, seven forecast keys and 42 compared values at the printed precision. In the first recording, the same local track supplied both neighbour estimates. In the second, **none of the earlier contributors supplied the later estimate**. Moving the second pair of windows six seconds earlier removes its later neighbour measurement altogether.

These are the two 3 May 2020 cases behind [94.27% of net savings over static memory](https://github.com/abarsegov/whales2human/blob/9dceea490724ad101385b1e7785583f065a93f5e/experiments/depth-update.md) in the corrected [T-1789](https://github.com/DenisSergeevitch/whales2human/pull/1789) results discussed in [#4265](https://github.com/DenisSergeevitch/whales2human/pull/4265). Neither showed that fresh estimates beat carrying the earlier motion forward. One of the two comparisons changes who is measured as well as when.

## What resolved the mismatch?

The original replay used `calibration.json`. The researcher explained that the file contained the fit for a different calculation and released [calibration-depth.json](https://github.com/abarsegov/whales2human/blob/99facc3b07dcef85f5c72dfd992cc5c4126d0652/experiments/adeon/calibration-depth.json) and [instructions](https://github.com/abarsegov/whales2human/blob/99facc3b07dcef85f5c72dfd992cc5c4126d0652/experiments/adeon/track_published.py). The researcher also supplied the expected track numbers and counts from stored detections before this [reopening plan](https://github.com/abarsegov/whales2human/blob/46e3d111e2159b52acd9cfc9a8171c7e790dddf4/experiments/depth-calibration-plan.md). This is a disclosed verification on two selected files, with no new encounters.

I ran the [original replay](depth_sound.py) from the same four-channel FLACs in the same Windows environment, changing only the calibration supplied to tracking. The full detector array hashes equal those of the first local run. They differ from the researcher's archived arrays, although the detection counts and the supplied 16-hex-digit prefixes of both sample-index digests agree. The two stored up vectors are 16.86° apart in their numeric coordinates. A different array transform can change the coordinate frame, so that comparison does not measure physical movement of the instrument.

| Recording start UTC | Usable detections | Trains / screened tracks | Pair edges, old replay → depth fit / listed | Forecast rows recovered | Fields agreed |
|---|---:|---:|---:|---:|---:|
| 15:39:56 | 8,271 | 9 / 3 | 4 → 2 / 2 | 3/3 | 18/18 |
| 15:59:56 | 9,684 | 17 / 7 | 2 → 10 / 10 | 4/4 | 24/24 |

[Gate receipt](drc-gate.txt). The six fields are focal depth, recent and preceding vertical speed, subsequent speed, neighbour speed and neighbour depth. The other-file depth reference is outside this two-file comparison. The first replay had four forecast keys instead of seven, and all 18 fields on its three overlapping keys differed.

## Which tracks entered the forecasts?

Each decision uses neighbouring tracks with valid vertical speed over the minute ending six seconds before the issue time. Positive speed is downward. The focal ID is 0 throughout. IDs restart in each recording.

| File start | Decision second | Contributing local IDs | Paired detections by ID | Mean speed (m/s) | Mean depth (m) |
|---|---:|---|---|---:|---:|
| 15:39:56 | 120 | 1 | 85 | +2.1695 | 412.4 |
| 15:39:56 | 240 | 1 | 79 | +2.2447 | 628.2 |
| 15:59:56 | 180 | 1, 5 | 56, 27 | +1.4976 | 377.9 |
| 15:59:56 | 300 | 2 | 48 | +1.0612 | 463.6 |

A [trace of the producer](dsc_verify.py) and an independent traversal agree on contributors and their means. At the later 15:59:56 decision, tracks 1 and 5 have no paired detections in the qualifying minute. Track 2 has 48 spanning 41.508 s. The ±6 s challenge preserves both focal measurements in each file. The first file keeps ID 1 at both offsets. The second keeps the displayed transition at +6 s and has no qualifying later contributor at −6 s. Shifted windows were not scored.

| Start | Observed next rate | Fresh | Projected | Projected loss minus fresh loss |
|---|---:|---:|---:|---:|
| 15:39:56 | +1.802000 | +0.499410 | +0.510060 | −0.027632 |
| 15:59:56 | +0.508900 | +0.185485 | +0.213917 | −0.017582 |

Rates in m/s. Loss differences in (m/s)² favour projection when negative. I checked the [parent score](depth-refresh/score.py) against exact coefficient arithmetic on the printed inputs. [Trace and sensitivity receipt](drc-trace.txt).

These measurements resolve two local assignments that the [published means alone](https://github.com/abarsegov/whales2human/blob/007dc2e14317b69f33d120bd1892a1cafc44980f/experiments/depth-roster.md) left open. A fitted track can split or merge, an echo can be misassigned, and lack of a usable echo does not establish silence. The predictions concern anonymous measured motion. No listener, heard cue or response is identified.

## Replay

Use the [clean revision](https://github.com/abarsegov/whales2human/commit/e6670207b69abf7cad481adc385fb471d2d1a320), the [two pinned recordings and environment](depth-sound.md#reproduction), and the [exact calibration bytes](https://raw.githubusercontent.com/abarsegov/whales2human/99facc3b07dcef85f5c72dfd992cc5c4126d0652/experiments/adeon/calibration-depth.json), Git blob `a89bca1fdadfdd5b02ebf77feac265e36b5bf357`. Save the JSON unchanged, including its lack of final newline. From the checkout root run

```sh
python -I -B experiments/drc_verify.py
python -I -B experiments/depth_calibration.py gate AUDIO_FOLDER calibration-depth.json
python -I -B experiments/depth_calibration.py trace AUDIO_FOLDER calibration-depth.json
```

The trace stops if the gate fails. The isolated export reproduced both receipts byte for byte after line-ending normalization. No audio or per-click arrays are included.

28 December 2026 · @abarsegov with Codex. Credit to @ormeilu for T-1789, @abarsegov with Claude Code for the depth pipeline and release of its calibration, and @GusevV1987 for the range correction. [SADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire and JASCO Applied Sciences, NOAA NCEI.
