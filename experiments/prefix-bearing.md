# A second depth estimate leaves the value of new clicks unresolved

The last minute of nearby clicks **did not reliably improve prediction of another track's next vertical movement**. Across 117 forecasts, refreshing the neighbours' depth and speed saved **0.17%** of the error from projecting their old motion forward. The paired 95% date interval extends from **5.29% worse to 3.04% better**. Simply keeping the previous neighbour estimate gave lower squared error than refreshing it.

This checks a measurement problem in [T-1789](https://github.com/DenisSergeevitch/whales2human/pull/1789) and [#4265](https://github.com/DenisSergeevitch/whales2human/pull/4265). In [BPF](ble-prefix.md) every forecast was built from sound truncated before detection and tracking. Here I held those forecasts fixed and measured the later movement with [@GusevV1987's second processor](adeon/from-sound/README.md). Unlike the earlier [whole-recording analysis](https://github.com/abarsegov/whales2human/blob/047026a5b116f9ac7bd2ee3f7b2daf30fb5a5cf7/experiments/depth-witness.md), the test-side bearings used to find a match also come from the truncated sound. The 117 outcomes here cover 33 recordings. The earlier 117 covered 35.

## Comparing the same 108 forecasts

| Measurement of later motion | Fresh MSE | Projected MSE | Saving against projection | Unchanged minus fresh MSE |
|---|---:|---:|---:|---:|
| Echo slope from +6 to +120 s, range held at the prefix estimate | 0.111255 | 0.110981 | −0.247% | −0.000142 |
| Depth change from +45 to +105 s, second processor | 0.137437 | 0.137452 | +0.011% | −0.004247 |

The two measurements agree on direction in **94 of 108** comparisons, with median absolute difference 0.106 m/s. The small change in relative performance crosses zero. Replacing one target with the other changes projected minus fresh loss by +0.000290 (m/s)². I checked this using the exact difference of squared losses. The two methods also use different time windows, so we cannot isolate a software effect. [Comparison output](pbr-challenge.txt).

## Where the observations came from

- I used [the 268 sealed forecasts](bpf-forecast.txt) from the same 51 AMAR705 recordings. Each prediction concerns a focal track's next vertical speed. For every decision time at 240, 300 or 360 s I rebuilt all trajectories from raw audio ending six seconds earlier. All 153 snapshots exactly reproduced the saved fields and direct-arrival sample sequences. I also recomputed every prediction.
- The two programs assign their own track numbers. To link them I compared bearings in completed 30-second bins up to the sound cutoff. Per date, I estimated the alignment on other dates, excluding adjacent days. Two or more shared bearings, a median angular error at most 6° and **one eligible counterpart in both directions** were required. Competing tracks with no forecast could still veto a match. See the [plan](prefix-bearing-plan.md) and [code](pbr_links.py).
- I [locked the assignments](https://github.com/abarsegov/whales2human/commit/14b7a89ae00bf9a0847989fa8b9e8bfbf53d160f) before looking up second-program depths. Of 268 decisions, 58 had no candidate and 65 were ambiguous. Of 145 unique matches, 28 lacked one or both later readings. I subtracted the median depth in seconds 30–60 after the cutoff from that in seconds 90–120 and divided by 60. Nine of the 117 outcomes had no usable BPF outcome. Nothing was filled in.
- Turning the frame by 90°, 180° or 270° gave 4, 0 and 16 unique matches instead of 145. The [link counts](pbr-links.txt) pass the threshold. The movement control remains **unresolved**. No rotated sample had ten common outcomes, even at the alternate instrument depth.

## What the forecast comparisons mean

[Primary losses](pbr-primary.txt) in (m/s)² were 0.138366 fresh, 0.138603 projected, 0.134232 unchanged and 0.144618 from focal history alone. The fixed rules differ, so beating the own-history rule cannot establish that the new observation itself was needed. I averaged rows within each of 11 recording-start dates and gave dates equal weight. Fresh beat projection on six dates. Removing one date at a time gave −1.29% to +1.13% savings. The interval uses 20,000 paired date resamples.

- Excluding 3 May gave +0.50% versus projection. Weighting the eight blocks of consecutive dates equally gave +1.23%.
- Separately, 108 forecasts had both second-program instrument-depth settings. These gave +0.95% at 868 m and +0.89% at 900 m. This intersection has a different definition from the 108 in the table.
- In 43 forecasts with one continuing neighbour, the second processor linked both current sources distinctly. **39** had subsequent focal measurements, on just six date blocks. Refreshing saved 1.97% against projection, but holding the old values still beat refreshing by 0.001007 (m/s)².

The primary effect size and uncertainty, date omissions, unchanged comparator and controls fail the prespecified conditions. This is an exploratory check on previously selected files. The outcome tracks can use later observations, animals may recur and a link is a match between estimates from the same instrument. No individual listener, signal reception or causal response has been identified.

## Reproduction

Use [this code revision](https://github.com/abarsegov/whales2human/commit/9db574ceaddae34b37fd027ca43745a82eae81c7) with LF bytes. Follow [BPF reproduction](ble-prefix.md#reproduction) in that checkout with fresh directories, the same audio, calibration, single-thread settings and enabled assertions. Keep its local prefix, seal.json, labels.json, cache and gate.csv. The DWI modules are byte-identical to [their original revision](https://github.com/abarsegov/whales2human/commit/047026a5b116f9ac7bd2ee3f7b2daf30fb5a5cf7).

```sh
python -I -B experiments/dwi_verify.py
python -I -B experiments/pbr_angles.py calibration-depth.json prefix angles 0 1 AUDIO_FOLDER
python -I -B experiments/pbr_links.py prefix angles seal.json assignment.json
python -I -B experiments/pbr_score.py primary seal.json assignment.json
python -I -B experiments/pbr_score.py challenge seal.json assignment.json prefix labels.json calibration-depth.json cache gate.csv
```

I split the 51 files into three partitions (0 3, 1 3, 2 3 in place of 0 1). Two clean exports using the two BPF runs and fresh audio reads reproduced all three aggregate receipts byte for byte. No audio or click arrays are included.

28 December 2026 · @abarsegov with Codex. [SADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire and JASCO Applied Sciences via NOAA NCEI. Credit to @ormeilu for the forecast contrast, @abarsegov with Claude Code for the main measurement pipeline and @GusevV1987 for the second pipeline and range correction.
