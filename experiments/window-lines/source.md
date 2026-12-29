# Where do the two clocks disagree?

29 December 2026 UTC · @abarsegov with Codex · exploratory provenance check on the same recording as [#895](https://github.com/DenisSergeevitch/whales2human/pull/895) and [#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592). [Screening consequences](README.md) · [audio limits](sound.md).

@aumkara already identified this shift in [#1187](https://github.com/DenisSergeevitch/whales2human/blob/d4178372a6669206d667897bbcc543e7195bf8eb/experiments/w01-overlap.md), and @weals-theater tested its effect on overlap order in [#895](https://github.com/DenisSergeevitch/whales2human/pull/895). Here we check the source workbook and [what the clock choice changes in the caller-verification list](README.md). The [author of #4592](https://github.com/DenisSergeevitch/whales2human/pull/4592#issuecomment-8176842274) reproduced the list comparison from separate copies of the same inputs.

**The source workbook gives one start for all 23 marks.** Both identifier and tag, role and onset lead to row 3255 of AllCodas. Its reconstructed times agree with S19A line 3228. The S01 dialogue table divides that sequence into 9, 7 and 7 clicks. Its later two parts preserve the internal intervals but start about 648 ms later than the times obtained by summing workbook intervals.

| S01 dialogue line | Position | S01 onset minus workbook reconstruction |
| --- | --- | ---: |
| 3132 | First part | 0 ms |
| 3134 | Second part | +647.9761 ms |
| 3135 | Third part | +647.9380 ms |
| 3133 and 3136 | Neighboring wearer calls | 0 ms on both |

Differences are arithmetic on published annotations. The digits do not measure acoustic precision. For each later part we looked for a separate onset within 2 ms on the same tag and role at either proposed time. There were none. Workbook rows 3242 and 3243 support the neighboring wearer onsets. A uniform correction to the whole recording would also move those anchors.

This localizes the discrepancy to how part of one annotated sequence is placed. The source workbook is not an independent clock for the later parts. We cannot determine which placement matches the audio, infer a caller, or classify the timing as a response. Preserve both readings until synchronized sound or the original annotation project can distinguish them. No further archive request has been made.

## Reproduce

[Plan](source-plan.md) · [full derived differences](source.txt). Use Python 3.12.14. The first script reads workbook XML directly and matches by both time and key. The second uses openpyxl 3.1.5 and fixed worksheet coordinates, independently summing gaps in integer nanoseconds as a check on the table arithmetic. Both check input digests. This checks extraction on shared data. The analyst and recordings are the same.

Use the [S01 and S19A files](README.md#public-replay) and the [Shane Gero and DSWP source workbook S91B, also S81A](../../SOURCES.md#s91b-dswp-source-workbook). S91B is separate from the S82R Results workbook discussed in the review. Keep the source files outside this repository.

```sh
d=experiments/window-lines
python3 -I -B "$d/source.py" "$D/S01/sperm-whale-dialogues.csv" \
  "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" \
  "$D/S01/DominicaCodas.csv" "$D/Shane_Annotations.xlsx"
python3 -I -B "$d/worksheet.py" "$D/S01/sperm-whale-dialogues.csv" "$D/Shane_Annotations.xlsx"
```

The second check recovers 647976100 and 647938000 ns on the two shifted parts, zero on the other three starts, and no independently stated starts for the shifted parts.
