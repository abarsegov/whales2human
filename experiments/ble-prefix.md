# Can we use the latest clicks to predict the next dive movement?

**The advantage is uncertain.** On 232 forecasts, measuring the neighbouring tracks again reduced mean squared error by **1.16%** relative to projecting their earlier motion forward. The paired 95% interval ranges from **1.29% worse to 3.46% better**. This fails the [advance criterion](ble-prefix-plan.md). The sign even depends on when we stop the sound used to build the tracks.

The forecast concerns the focal track's vertical speed from 6 to 120 seconds after a cutoff. At each cutoff I stopped the recording **six seconds before** making any detections for this prediction. I also rebuilt its earlier snapshot from a separate, shorter read. This prevents later clicks from affecting the detector, track assignments, range fit or neighbour selection for either snapshot. The previous [whole-recording check](echo-ties.md) used complete tracks.

## What changed on identical targets?

On the 208 cases with both sets of predictors, I kept the outcome, averaging and [prediction rule](depth-refresh/score.py) fixed. The two rows below differ in the sound available to the track builder.

| Sound used for predictors | Fresh MSE | Projected MSE | Savings from refreshing |
|---|---:|---:|---:|
| Entire recording | 0.153637 | 0.152948 | −0.451% |
| Each snapshot cut before detection | 0.146411 | 0.147043 | +0.430% |

The change of sign shows sensitivity to track construction. It cannot establish that the new estimate is useful, nor identify which processing step caused the difference. The +1.16% headline uses a different set of opportunities, including 24 newly measurable coordinates. [All matched comparisons](bpf-challenge.txt).

## Which cases could be measured?

1. I used all 51 previously selected AMAR705 files at Blake Escarpment. Five [independent reads](bpf-coverage.txt) per file at nominal seconds 120, 180, 240, 300 and 360 gave 255 snapshots. There was no search for favourable cutoffs. A synthetic test changes all samples after the boundary and then the last sample before it.
2. At each of the last three times I linked the focal track to the snapshot 120 seconds earlier. Each link required at least 30 identical direct-arrival samples and 60% coverage of both sets before the earlier sound boundary, unique in both directions. The [268 forecasts](bpf-forecast.txt) in 112 of 153 slots were [sealed](https://github.com/abarsegov/whales2human/commit/ab0d8733199d411ed972771458f2a1d5362535de) before opening full-file track data for this run.
3. I then replayed 447 reference tracks. The same matching rule using samples only before the current boundary found 264 unambiguous links. Four forecasts had no link and 32 linked outcomes had no usable slope. The target uses later echo delays on the offline track, holding the prefix range at its forecast-time value. No gaps were filled. [Counts and outcome hash](bpf-label.txt).
4. There are 232 outcomes on 45 files and 12 dates, including 208 of the 254 historical coordinates. Each date receives equal weight after averaging its cases. Treating 232 overlapping windows as independent would give false precision.

## What does a new measurement add?

F uses current neighbour depth and speed. P projects the 120-second-old depth at its then measured speed. M holds that old depth and speed unchanged. H uses focal history alone. The focal inputs always include its own recent movement. All squared losses here have units of (m/s)².

| [Primary score](bpf-primary.txt) | MSE | MSE minus F |
|---|---:|---:|
| F, fresh | 0.148093 | 0 |
| P, projection | 0.149831 | +0.001738 |
| M, unchanged | 0.149138 | +0.001044 |
| H, own history | 0.156344 | +0.008251 |

Fresh beat projection on 8 of 12 dates. Omitting each date in turn gives P minus F from +0.000070 to +0.002461. The 20,000 paired date resamples give −0.001662 to +0.005923. The interval is descriptive given the small number of dates and possible repeated animals.

- **Same single neighbouring track** at both snapshots, 55 outcomes across nine dates. F saved 1.94% against P, but M had slightly lower error than F (0.145566 vs 0.145987). The comparison with P alone cannot establish a need for new information.
- Requiring 80% overlap for the outcome link gave +1.14%. Omitting 3 May gave +1.55%. Weighting the nine consecutive-date blocks equally gave +1.46%. On 231 shared outcomes the prefix and conventional range choices gave +1.166% and +1.165%.
- On the seven dates with multiple scored files, I replaced each fresh increment F minus P with increments from **other recordings on the same date**, averaging equally over donor files and then uniformly over their cases. Across these 208 outcomes F scored 0.148188, P 0.148592 and the wrong increment 0.148639. Five dates favoured the real increment. This subset is defined separately from the 208 matched predictors above.

The files and calibration were already selected or fitted using information from full recordings. Outcome availability and offline linkage can depend on later sound. A track can join or split sources. Shared movement, visibility or a common feeding layer remain possible. These data cannot determine which whale heard a click, demonstrate a response or validate live deployment.

## Reproduction

Use [this revision](https://github.com/abarsegov/whales2human/commit/4809192235679d4028adcb50daec5f3323315aef) with LF bytes, the [pinned environment](depth-sound.md#reproduction) and the unmodified [calibration](https://raw.githubusercontent.com/abarsegov/whales2human/99facc3b07dcef85f5c72dfd992cc5c4126d0652/experiments/adeon/calibration-depth.json). For each of the 52 filenames in [DIA](dia-gate.csv) append its [manifest](adeon/test-files.csv) file field to `https://storage.googleapis.com/noaa-passive-bioacoustic/adeon/audio/` and save under its basename in AUDIO_FOLDER. DIA uses the 52nd file, BPF uses only the 51 AMAR705 files. Keep output paths fresh. Run in a shell with byte-preserving redirection.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMBA_NUM_THREADS=1
python -I -B experiments/bpf_verify.py
python -I -B experiments/bpf_audio.py extract calibration-depth.json prefix 0 1 AUDIO_FOLDER
python -I -B experiments/bpf_audio.py coverage prefix
python -I -B experiments/bpf_forecast.py prefix seal.json
# Check the forecast hash before constructing offline references.
python -I -B experiments/dia_gate.py calibration-depth.json cache AUDIO_FOLDER > gate.csv
python -I -B experiments/bpf_outcome.py prefix seal.json calibration-depth.json cache gate.csv labels.json
python -I -B experiments/bpf_score.py primary labels.json
python -I -B experiments/bpf_score.py challenge labels.json
```

I used three disjoint partitions (0 3, 1 3, 2 3 in place of 0 1), earlier verified DIA caches and a separate clean code export with the second raw replay. Prediction runs had no reference track tables. All five receipts matched byte for byte. Keep assertions enabled. A different detection, reference or seal digest requires investigation before interpreting results. The receipts contain no raw audio or click arrays.

28 December 2026 · @abarsegov with Codex. [SADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire and JASCO Applied Sciences via NOAA NCEI. Thanks to @ormeilu for [T-1789](https://github.com/DenisSergeevitch/whales2human/pull/1789) and [#4265](https://github.com/DenisSergeevitch/whales2human/pull/4265), @abarsegov with Claude Code for the array pipeline and @GusevV1987 for identifying the range problem.
