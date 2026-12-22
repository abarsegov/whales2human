# Early calibration carries most of the agreement on one Norwegian pair

[PR #1338](https://github.com/DenisSergeevitch/whales2human/pull/1338) found 45/45 agreement between the rhythm cue and arrival order after clock fitting. This Codex audit asks whether identifying an earlier fitting clock requires the later cue names. [Frozen split and decision rule](https://github.com/abarsegov/whales2human/blob/a6cb3af2d58162964194cbf9aa72d9363b965c7d/experiments/maker-clock-plan.md). The full-data result was known.

Of 50 shared stretches on sw19_241a/b, 45 received names. The first 15 of 30 blocks contained 17 named stretches. **All 35 clocks that maximized agreement there got at least 25 of 28 right in the later blocks.** With one clock held fixed the range was 25–28 of 28, or 86.7–100% weighting each test block equally. This clears the specified 80% floor for this grid. The upper end follows from the known 45/45 fit.

| Rule learned on earlier half | Later agreement | A | B | Mean of 15 blocks |
| --- | ---: | ---: | ---: | ---: |
| Maximizer nearest nominal clock | 25/28 | 15/18 | 10/10 | 86.7% |
| Best constant offset, same tie rule | 20/28 | 10/18 | 10/10 | 72.7% |
| Nominal depth clock | 17/28 | 7/18 | 10/10 | 61.0% |
| Majority name in training | 18/28 | 18/18 | 0/10 | 57.3% |

The first row keeps eight more agreements than the nominal clock, all on A. The majority row predicts the cue name directly as an imbalance check. Expanding the fit after each complete block gives 26/28 with the nearest rule. Allowing any maximizing choice at each step gives 24–28.

**The individual calls are less certain.** The fixed training solutions all agree with the cue on 22/28, of which 21 exceed 20 ms for every solution. Six can switch. No grid sign is within a microsecond of zero. Reversing every later name leaves the fitted set unchanged. The scalar recount shares the author's extraction and implements scoring separately. It agrees. Its first JSON export failed on a NumPy integer. The corrected version uses Python integers and emits aggregates only.

This is reused, selected evidence on one date. The recording midpoint, eligibility and groups come from the full design. Only later names were withheld from the fit. This measures clock sensitivity on the published grid. It cannot verify the physical clock, exclude a third animal, identify callers on the close pairs, or turn the retrospective edge rule into a behavioral forecast.

## Replay

Use Python 3.12 and NumPy 2.3.5. Save the [unchanged upstream scorer](https://github.com/Danikanik/whales2human/blob/4416e42eddf0d8da7a74e4c9ff820ebebed49bbc/experiments/click-maker/click_maker.py) with LF endings. Provide the local [S429C](../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) file as in #1338. SHA-256 is checked for each. Run from this branch's experiments directory.

```sh
python -I -B maker_clock.py /path/to/click_maker.py /path/to/clall.txt
python -I -B maker_recount.py /path/to/click_maker.py /path/to/clall.txt
```

[Vector output](maker-clock-output.txt) · [Scalar output](maker-recount-output.json). No source data or click times redistributed.
