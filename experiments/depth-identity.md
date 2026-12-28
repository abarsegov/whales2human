# In 27 updates with the same single neighbour, the newer estimate did not reliably help

The acoustic replay limits this comparison. **Only 15 of 52 recordings passed the full reproduction check**, covering 54 of 257 updates. On those files, the same single neighbouring track supplied both measurements 27 times. Its newer depth and speed raised the mean squared forecast error by 0.15% relative to projecting its old motion. Uncertainty spans both improvement and harm. The direction reversed when one date was left out.

This is an exploratory audit of the [corrected comparison](https://github.com/DenisSergeevitch/whales2human/pull/4265) by @ormeilu. The [plan](depth-identity-plan.md) preceded the new traces. Earlier scores and the [two May assignments](depth-calibration.md) were already known. No dates were held back for independent confirmation.

## The acoustic check

I verified the lengths and SHA-256 digests of all 52 four-channel files before detection, including the Savannah recording. The [detector and tracker](adeon/scan.py) used the [depth-specific array fits](https://github.com/abarsegov/whales2human/blob/99facc3b07dcef85f5c72dfd992cc5c4126d0652/experiments/adeon/calibration-depth.json). The same click trains went through the ordinary pair screen and corrected [forecast writer](adeon/depth_checks.py). Recorded station depth is 868 m for BLE and 790 m for SAV.

- [Per-file checks](dia-gate.csv) cover 390,479 detections, 373 listed pairs and 535 published rows in the 52 files. Across files, the symmetric differences total seven pair entries and one forecast key. **1,337 of 3,210 compared printed values differ**. The six fields are the last, preceding and future focal rates, current focal depth and neighbour rate and depth. Earlier depth from other files plays no role.
- Three files differed in edges, another in keys, 33 only in values. The 15 complete matches contain 119 rows and 714 matched fields. On the same computer an independent export and second run from the audio reproduced the entire gate and both downstream outputs. This establishes local repeatability and leaves the cross-processing disagreement open. A failed file cannot establish membership in the original analysis.
- In an initial Windows export Git converted line endings. The source pin check stopped before detection. The LF export used below matched all pins.

## Who was measured?

For each focal track I compared estimates 120 seconds apart. I [traced the original forecast calls](dsc_verify.py), rebuilt the eligible groups directly and verified their means, the pair graph and exact losses. All 18 [previously forced singleton cases](https://github.com/abarsegov/whales2human/blob/007dc2e14317b69f33d120bd1892a1cafc44980f/experiments/depth-roster.md) on accepted files agreed. The other 14 forced cases lie outside this audit's exact coverage.

| Contributing local tracks | Updates | Files | Dates | Projected minus fresh MSE |
|---|---:|---:|---:|---:|
| Same single track | 27 | 9 | 7 | −0.000530 |
| Same multiple tracks | 10 | 4 | 3 | +0.003839 |
| Changed, some in common | 13 | 4 | 3 | −0.005971 |
| Complete turnover | 4 | 4 | 4 | −0.003731 |
| All exact files | 54 | 15 | 8 | +0.000410 |

A positive number favours refreshing. Each row averages errors within calendar dates then weights dates equally. Files and dates can occur in multiple rows. These tiny subgroups cannot establish differences between categories. See [all comparisons, additive decomposition and date counts](dia-primary.txt).

The target is mean vertical movement estimated by fitting a line from 6 to 120 seconds after cutoff. Fresh and projected use the same [fixed rule](depth-refresh/score.py), differing in the neighbour summary. For one stable neighbour the MSEs in (m/s)² were 0.352405 fresh, 0.351875 projected, 0.375857 static and 0.390243 from focal history alone. Relative savings against projection were −0.15% (95% paired date bootstrap −1.49% to +5.24%, 20,000 draws). Fresh won four dates and lost three. The five consecutive-date blocks fall short of the planned eight.

## Attempts to disprove a gain

- Requiring the same track and usable focal measurements at both ±6 second window shifts retained 23 updates. Savings were −0.10%. The shifted windows check membership only.
- Omitting 3 May gave +3.01% on 26 updates from just four blocks. The choice of dates matters. The primary result and the deletion checks fail the advance criteria.
- Among 50 comparisons with someone in common, savings were −0.077% with the actual groups and +0.024% using only their intersection at both endpoints. Both intervals included zero. [Challenge output](dia-challenge.txt).

These are selected files from a previously studied sample. A tracker can split or join animals. Prior rate and depth windows end six seconds before cutoff, but track construction and the pair screen use whole files. Repeated animals are unknown. No attribution to a particular listener, receipt of a signal or causal response follows.

## Reproduction

Use the [clean code revision](https://github.com/abarsegov/whales2human/commit/5e3355ac4329eb23ff62943ba215b17b04655578), LF bytes, [DRC environment](depth-sound.md#reproduction) and exact [fit bytes](https://raw.githubusercontent.com/abarsegov/whales2human/99facc3b07dcef85f5c72dfd992cc5c4126d0652/experiments/adeon/calibration-depth.json). For each recording in [the gate](dia-gate.csv) append its [manifest](adeon/test-files.csv) file field to `https://storage.googleapis.com/noaa-passive-bioacoustic/adeon/audio/` and keep the basename. The program determines the 52 names from the forecasts before reading audio. Pass one or more directories with exactly one copy of each input. Use a new cache directory and keep assertions enabled.

```sh
python -I -B experiments/dia_verify.py
python -I -B experiments/dia_fixtures.py
python -I -B experiments/dia_gate.py calibration-depth.json cache AUDIO_FOLDER > gate.csv
python -I -B experiments/depth_identity.py primary calibration-depth.json cache gate.csv
python -I -B experiments/depth_identity.py challenge calibration-depth.json cache gate.csv
```

28 December 2026 · @abarsegov with Codex. [SADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire and JASCO Applied Sciences, NOAA NCEI. Credit to @abarsegov with Claude Code for the array fits and pipelines and @GusevV1987 for identifying the range issue. No source audio or detection arrays redistributed.
