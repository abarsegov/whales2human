# The same 19 peaks form three worksheet rows and two acoustic groups

In the May example in [#3111](https://github.com/DenisSergeevitch/whales2human/pull/3111#issuecomment-8090091885), the middle profile starts on the **eighth peak** of the long train already reported by [#404](reply-gap-audio-checks.md). Both segmentations locate the marks. The rule for separating successive series changes whether an A-B-A comparison can be made.

[Plan before the cross-check](https://github.com/abarsegov/whales2human/blob/6347084375d3dc797ffe666f3ff9cd68b0a83131/experiments/may-segmentation-plan.md) · 26 December 2026 UTC · @abarsegov with OpenAI Codex. This example was selected after the three times, profile estimates and long-train span were published. One previously inspected mono recording, sw140b_Coda_27 in [S04](../SOURCES.md#s04-may-recordings), Gubnitsky, Mevorach, Gero, Gruber and Diamant [2025](https://doi.org/10.1038/s41598-025-97009-z), Dominica Sperm Whale Project fieldwork and Project CETI annotation.

## Where the three times land

| Cited time in s | Excel row | Marks | Role field | Worksheet IPI in ms | Peak within group under T-404 |
| ---: | ---: | ---: | ---: | ---: | --- |
| 123.070 | 21 | 7 | 1 | 3.40 | 1 of 12 |
| 124.927 | 22 | 5 | 0 | 2.53 | 8 of 12 |
| 127.926 | 23 | 7 | 1 | 3.33 | 1 of 7 |

- [Worksheet](ms01b.txt). All starts match within 0.4 ms. Both rows marked 1 meet the [T-124](reply_direction_2018.py) wearer screen around 3.34 ms. The row marked 0 is an outside role. The last row starts 0.367 ms after the rounded endpoint, so only the first two rows intersect the literal closed interval ending at 127.926 s. The worksheet IPI values are separate from the three acoustic profile estimates in #3111.
- [Audio](ms02.txt). Reapplying the [T-404](reply_gap_audio.py) rule gives 153 reference marks and threshold 0.208497. The first two series form one group spanning 3.109 s. It exceeds the three-second limit, so the rule discards that whole group. The third group of seven spans 1.301 s and passes.
- [Nine settings](ms03.txt). At 0.5, 1 and 2 times that threshold and 0.75, 1 and 1.25 s as the maximum within-group gap, all three start peaks remain. The pattern 113 means the first two anchors share the first group and the third begins a separate group. None yields three distinct accepted groups.
- [Additional check after the start results](ms04b.txt). Recomputed the filter in double precision and grouped its peaks in a second implementation. Compared all 19 marks in order with no time shift. Largest absolute discrepancies were 0.0333 ms in the first group and 0.0500 ms in the second. The worksheet intervals across the two boundaries are 535.233 ms and 1,747.233 ms. They fall on opposite sides of every tested split threshold.

This is a useful fixed case for a future path replay. Count recovery of the 19 peaks separately from recovery of three groups. The worksheet and audio concern the same underlying sound. Neither role labels nor matching times establish source identity on this disputed file. The check does not reproduce the profile estimator in #3111 or test its proposed one-source versus two-source simulation.

## Reproduce

Use the original 14 primary sw140b workbooks in [inputs.sha256](inputs.sha256) and the original file 27 FLAC in [may-audio.sha256](may-audio.sha256) in one directory S04. No recordings or worksheets are included. Python 3.12, NumPy, SciPy 1.16.3 and SoundFile 0.13.1. From the repository root run

```sh
python3 experiments/may_segmentation.py "$S04" labels
python3 experiments/may_segmentation.py "$S04" audio
python3 experiments/may_segmentation.py "$S04" grid
python3 experiments/may_segmentation_check.py "$S04"
```

[Reader and grouping](may_segmentation.py) · [ordered check](may_segmentation_check.py). The ordered check shares the workbook reader and voice screen. The sample times are compared on the original zero-offset clock.
