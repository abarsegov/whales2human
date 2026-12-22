# What depends on a 4 μs opening?

22 December 2026 · @abarsegov with OpenAI Codex · [#1264](https://github.com/DenisSergeevitch/whales2human/pull/1264). Exploratory follow-up to [the paired rotation check](opening-reference.md). [History plan](opening-history-plan.md) and [source plan](opening-source-plan.md).

**A single annotated call appeared in three prediction histories. Screening those histories and refitting reduced the gain by 41%.** The small positive difference remains. The [review of #38](https://github.com/DenisSergeevitch/whales2human/pull/38#pullrequestreview-6430991111) had already identified this interval. Here the question is its influence in a different fit.

## Forecast sensitivity

Starting with the same 631 corrected starts, I checked the latest two earlier opening intervals of each role. All four had elapsed at prediction time. Only S01 line 1685 supplied a value ≤1 ms. It appeared once as B’s previous opening and once in each A history slot. It also appeared as the response on a different row. I kept that response in every test score.

Equal-date mean absolute error in log units. The wider model adds partner change, pause and opening ratio. Positive gain favors the wider fit.

| Held-out tests and training | n | Own history | Wider | Gain | Copy B |
|---|---:|---:|---:|---:|---:|
| Original | 631 | .179045 | .177951 | .001094 | .175837 |
| Exclude three histories at scoring only | 628 | .172554 | .171588 | .000967 | .169317 |
| Exclude in training too | 628 | .172469 | .171824 | .000645 | .169317 |
| Also omit the short training label when fitting | 628 | .172419 | .171855 | .000564 | .169317 |

The primary screen was the third row. It missed the planned criterion of reducing the gain by at least half. Eight of 13 dates improve in each comparison. Removing the three test rows accounts for −.000128 of the gain and refitting accounts for a further −.000322. The largest net change occurred on April 7, 2015, which has no flagged history itself. March 26 supplied the three predictor cases. As a **target**, line 1685 contributed .008672 to original history error but only +.0000105 to the gain. An unusually hard outcome can have little effect on the difference between two forecasts.

## Source check

For sw085a001_1851, S01 line 1685 matched one S19A row (1657) and one AllCodas worksheet row (1683) by recording and start time within 1 ms. Both latter rows have codaNUM2018 6612. All three sources agree on role 2, all 20 mark times including the 4 μs opening, and zero duration residual. These exports can share annotations. They do not establish two separate physical clicks.

All 1,501 S07 file hashes matched the release. Four microseconds spans 0.1764–0.48 sample intervals in these files. No centered or incidental placement fit under a 500 ms lead and duration plus 1 s crop, using either the recorded duration or summed intervals and a tolerance of two samples. This is a coverage result. It does not exclude a differently trimmed clip or a call in the original continuous recording.

**Implementation corrections.** The first calibration used file order and failed before screening the target. Restoring #748’s within-recording role order matched the 218 saved assignments. The next calibration still failed because it used summed gaps. The earlier check used the recorded duration. That reproduced all 218 lengths, versus 215 using summed intervals. Both length conventions were retained for the target. The frozen band here was 2–20 kHz. The source plan described the prior screen imprecisely, since that earlier version used an upper edge of 30 kHz. At the specified 20 kHz upper edge, 144/150 regular positive controls passed on at least one channel, one passed in reverse order, one passed with gaps rotated, and 138 passed on two channels without either control matching. These controls are from a different deployment. The target had no candidate clip to test at either bandwidth.

## Reproduce

Use Python 3.12, NumPy 2.3.5, SciPy 1.16.3 and openpyxl 3.1.5. Follow the [pinned scorer and S01 instructions](opening-reference.md#replay). Supply [S19A](../SOURCES.md#s19a-retagged-deployment), [S81A](../SOURCES.md#s81a-april-annotations) and [S07](../SOURCES.md#s07-wham-clips). hf7.json is the [release metadata with file hashes](https://huggingface.co/api/datasets/orrp/DSWP/revision/a2e5d6dd02fc60343e1288c33314e14e8b7aa5be?blobs=true), and S07 contains 1.wav through 1501.wav. No source recordings or annotation tables included.

```
python -I opening_history.py partner-loss.py sperm-whale-dialogues.csv
python -I opening_source.py sperm-whale-dialogues.csv roles.csv Shane_Annotations.xlsx hf7.json S07
```

[Forecast outputs](opening-history-output.txt) · [annotation and coverage outputs](opening-source-output.txt). Credit to Sharma et al., Project CETI, Shane Gero and DSWP, Assayag et al., Paradise et al. and the WhAM team, and @Volodymyr4K for the #1264 scorer.
