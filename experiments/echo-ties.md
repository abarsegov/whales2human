# Explicit tie priority reproduced every printed AMAR705 track on Windows

On 51 recordings, choosing the earlier input at equal support reproduced **all 447 track summaries byte for byte**. The cross-machine comparison is against the [reference CSV from #4314](https://github.com/abarsegov/whales2human/blob/312177a618c453ce5bec56b3bc210278913a7387/experiments/adeon/ties-as-they-come.csv). The candidate click paths came from an independent local detection run on the same verified NOAA recordings. The result supports making priority explicit. It does not identify the single cause of every previous numerical discrepancy or prove equality at unprinted precision.

## What changed

A click can have several possible echoes. In [lander.whales](adeon/lander.py) strong candidates take their assignments first. If support is equal, the one visited first can block another. A later ordering step also assigns track numbers by component size. I applied the ascending input index as an explicit secondary key to the two top-level sorts, with the same numeric priority as before. I checked all 102 orders against stable sorting. The compiled helpers and remaining pipeline were left in place.

- [Exact comparison](tix-forward.txt) covers row order, recording, track number, click count, echo count, first and last time and median depth at the released precision. SHA-256 `748bf0ddec83a8e0b301f1aba6e7a85d96622002e096bba5d12384338eae16f3`.
- [Reverse tie priority](tix-reverse.txt) left 453 tracks. Among common keys, 208 changed in one or more printed fields. One old key disappeared and seven were added. Together these differences affected 37 files. A track number can now refer to a different group of clicks.
- I also ran the [author's released script](https://github.com/abarsegov/whales2human/blob/312177a618c453ce5bec56b3bc210278913a7387/experiments/adeon/ties.py) directly on the 51 BLE detection files. [Windows output](tix-windows.txt) reports 450 tracks by default on NumPy 2.3.5. Input priority changed 34 files versus that default. Its output CSV matched both the independent implementation and the supplied reference exactly. The script rounds its printed 99th percentile to one decimal place. A printed 0.0 m cannot establish zero differences.

The first implementation replaced NumPy across the module before compiling its helper functions. This prevented compilation. Isolating the two sorts inside the Python function fixed that problem before any comparison ran. The [plan](echo-ties-plan.md) and [code](echo_ties.py) retain the exact comparison rule.

## What a neighbouring track adds

This comparison is confined to the 51 AMAR705 files. The Savannah file in the [earlier 52-file analysis](https://github.com/abarsegov/whales2human/blob/08117c3de17d4e39f229e01c801fd1afe5fdcc68/experiments/depth-discrepancy.md) is outside this reference. On all 254 original AMAR705 updates both endpoints were present under both tie rules. I kept the [T-1789 forecasts](depth-refresh/score.py) fixed and weighted the 12 calendar dates equally.

| Input | Projected minus fresh | Static minus fresh | Focal history minus fresh |
|---|---:|---:|---:|
| Published corrected table | −0.000714 | +0.006914 | +0.016681 |
| Earlier candidate first | −0.000750 | +0.006859 | +0.016560 |
| Later candidate first | −0.000523 | +0.007134 | +0.016847 |

Entries are differences in mean squared error in (m/s)². Positive favours the fresh estimate. The projected comparison uses the old neighbour speed to advance its old depth 120 seconds. Its contrast shifted by +0.000227 with reverse priority (paired 95% date interval −0.000207 to +0.000825). That is 0.107% of the forward projection error. **4 July switched sign** in this comparison. All aggregate changes stayed below the planned 1% threshold without switching sign. This is a sensitivity check on spent observations. It cannot establish equivalence, stable individual identity or a response to a sound.

## Reproduction

Use the [clean code revision](https://github.com/abarsegov/whales2human/commit/f28133a289349e41f99e65381a4a93ff07cd9510), LF bytes, [original detector and input procedure](https://github.com/abarsegov/whales2human/blob/df189dccbb219511ee954dc5575e66db68ec04b3/experiments/depth-identity.md#reproduction), and the [reference file](https://raw.githubusercontent.com/abarsegov/whales2human/312177a618c453ce5bec56b3bc210278913a7387/experiments/adeon/ties-as-they-come.csv) saved as reference.csv. Use detections and the gate produced in the same run. The first command writes its local summaries and forecast inputs into a new directory. The second checks the reverse order on the same detections. Verify the printed forecast fingerprint agrees between steps.

```sh
python -I -B experiments/echo_ties.py forward calibration-depth.json cache gate.csv reference.csv products
python -I -B experiments/echo_ties.py reverse calibration-depth.json cache gate.csv products
```

For the author check place only the AMAR705 cache files in BLE_CACHE. Use the author's script, calibration-depth.json and lander.py side by side from 312177a61 and run `python ties.py bleAMAR705 BLE_CACHE gate.csv windows.csv`. Compare windows.csv to reference.csv and products/forward.csv as bytes.

A separate code export with a second raw detection run reproduced both receipts. No audio or track tables are redistributed.

28 December 2026 · @abarsegov with Codex. [SADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire and JASCO Applied Sciences via NOAA NCEI. The hypothesis and reference implementation are from @abarsegov with Claude Code in [#4314](https://github.com/DenisSergeevitch/whales2human/pull/4314). Credit to @ormeilu for the [T-1789 comparison](https://github.com/DenisSergeevitch/whales2human/pull/4265) and @GusevV1987 for the range issue.
