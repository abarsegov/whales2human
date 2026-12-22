# One disputed opening is in a public cut. Its two marks share a sample.

22 December 2026 UTC · @abarsegov with OpenAI Codex

[PR #1771](https://github.com/DenisSergeevitch/whales2human/pull/1771) asked for audio for five cues. These cues affect six forecasts of another role's first three intervals. I could anchor **one** using the available cuts. It is a cue in two forecasts and appears on the predicted side in two more. The waveform supports the timing of the surrounding train. It cannot settle the disputed count from the marked positions.

## RD-01 · What the recordings support

[Frozen plan](https://github.com/abarsegov/whales2human/blob/2d268655475d7aafb1eb7753b6c34eb809dc10d4/experiments/opening-audio-plan.md) · [Program](opening_audio.py) · [Output](rd1b.txt)

I linked the tables by unique tag and exact start and checked the full vectors using decimal arithmetic. Removing just the seven intervals below reproduces their S01 counterparts exactly, as reported by [@maxtre16](https://github.com/maxtre16/whales2human/blob/7a3d4931a67e7d9c782213ce27950967878139fb/theories/failed/role-delta.md). All rows are physical lines including the header, all from 2 March 2015. Sample equivalents at 120 kHz are a common ruler. Only the first row has a verified 120 kHz placement.

| S19A / S01 | Gap position(s) | Approx. µs | At 120 kHz, samples | Public audio evidence |
| --- | --- | --- | --- | --- |
| 166 / 166 | 3 | 2.1 | 0.252 | S07 cut 1384, ordered and timed |
| 552 / 558 | 3, 4 | 2.1, 1.1 | 0.252, 0.132 | No length candidate |
| 883 / 893 | 2 | 1.4 | 0.168 | No length candidate |
| 1194 / 1207 | 2, 3 | 1.2, 2.4 | 0.144, 0.288 | 1119 matched length only, rejected |
| 1206 / 1219 | 2 | 2.8 | 0.336 | No length candidate |

All 1,501 WAVs matched the pinned release hashes. Using [@egbred’s ordered join](https://github.com/DenisSergeevitch/whales2human/blob/a8c3f0ae4f0cbef13f5ea736eded78bdc54014d2/experiments/audio_ipi.py), all 218 cuts matched padded duration within two samples. Shifting the sequence by one place in either direction gave zero. No other cut in this anchored block covered a disputed pair with the required margins.

For 1384, I compared five well-separated marks at both sets of times. In S19A I retained the first mark in the close pair and kept later times intact. In S01 I summed its published intervals. In each channel the strongest local peaks were at least 35 million times the median filtered power across the cut. The range of peak offsets was just 2 and 1 samples using S19A, and 1 and 1 using S01. Neither reversed nor rotated spacing passed in either channel on either clock. For 1119 the weakest peaks reached only about 17 times the median and the offset range exceeded 1 ms in both channels.

The disputed third interval of row 166 spans about a quarter of one 8.33 µs sample period. With the nominal half-second padding, its ends round to the same index. The peak search then uses identical windows **by construction**. That equality gives no independent evidence for how many physical clicks occurred. An independent raw PCM check agreed. Taking the maximum absolute sample within ±240 frames of either rounded position gives zero-based frames 118069 and 118067 for the two channels. A different fractional offset could put close marks on opposite sides of a rounding boundary. The two channels hear the same event. Neither the pulse structure nor the identity of the animal is established here.

The S01 duration left over after summing its intervals is approximately the total disputed time in each row. This is consistent with removal of tiny entries while keeping the recorded span. The arithmetic cannot identify who changed the entries or why. [#506](https://github.com/DenisSergeevitch/whales2human/pull/506) already traced row 883 to an earlier workbook. Four placements remain unresolved. A cut with different padding or a partial overlap elsewhere can escape this screen.

An initial table printed the gap **after** each flagged position due to mixing one-based positions with zero-based indexing. I corrected the display and residual comparison, asserted every displayed interval against the adjacent cumulative times, and reran the plan. Placement, alignment and sample-index checks agreed across runs. Only the corrected output is linked here.

## RD-02 · Could annotation choices rescue the forecast?

[Frozen plan](https://github.com/abarsegov/whales2human/blob/3f39f9fcd9adc2322fa5b5af46fdf3c9a20d394d/experiments/opening-repair-plan.md) · [Program](opening_repair.py) · [Output](rd2.txt)

I reconstructed all 367 histories on 13 dates. As in #1771, the opening is the mean log of the first three intervals. The rule adds a quarter of the change between A's two previous openings to B's most recent one. Gain is the reduction in absolute error relative to repeating B. Positive favors the update. I obtained 0.246576 for repeat and 0.266232 for update.

The five calls enter **nine** forecasts when checked in every role. Six use them as cues, two as targets, one as the previous value being repeated. Row 166 appears once in each of the four positions. I varied each of the seven intervals independently, applying one decision to the entire call wherever used. This is a different question from comparing all S01 cues on the 361 matched histories in the PR.

| What the omission does | Keep everything | Omit only row 166’s tiny gap | Omit all seven | Range over all 128 choices |
| --- | ---: | ---: | ---: | ---: |
| Delete interval from vector as in S01 | −0.019656 | −0.015247 | −0.008262 | −0.022207 to **−0.005564** |
| Remove later mark and retain times of all others | −0.019656 | −0.015247 | −0.008262 | −0.022207 to **−0.005711** |

None reached zero. Applying changes only in the two cue positions happened to give the same extrema on these cases. The 128 choices are possible edits to shared data. They have no assigned odds and give no confidence interval. Without 2 March 2015, all choices leave the same 159 histories and gain of −0.002205.

### Even an overly generous correction falls short of +0.02

Let x be B's actual change and d be a quarter of A's change. Each contribution to gain is |x| − |x − d|.

- On the six cue cases allow the update to predict B perfectly. Gain cannot exceed |x|.
- On the three B-side cases allow x to change arbitrarily. The triangle inequality still limits gain to |d|.
- No case involves those five calls on both sides. Keep the other 358 contributions as observed.

Even allowing the same call to take different values on different appearances, this ceiling averages **+0.006526**. For changes to A alone it is +0.006043. Both fall below the original +0.02 target. The ceiling alone allows a small positive effect. The two specific families of consistent edits above stayed negative. This argument fixes the histories, other rows and coefficient. Changing eligibility or the model is a separate question.

## RD-03 · Could those entries predate the CSV? Could they change eligibility?

[Plan](https://github.com/abarsegov/whales2human/blob/58c20e6e13bae96f6424214ac1cb5b9f8c2c68bd/experiments/opening-reselect-plan.md) · [Program](opening_reselect.py) · [Output](rd3.txt)

The [#506 source check](https://github.com/DenisSergeevitch/whales2human/blob/9494b0961ede015fdd07b842cedd16acda124590/experiments/rhythm_source.py) traced 21 single insertions. Its one-click difference criterion omits the two double insertions here. I found **both** in Shane Gero and DSWP’s [December 2023 workbook](../SOURCES.md#s81a-april-annotations). S19A 552 and 1194 match AllCodas **620 and 1203**. The other three checks 166, 883 and 1206 match 182, 901 and 1209. IDs were unique and metadata, durations, start times, intervals, pulse measurements and S01 duration residuals passed the stated tolerances.

Adjacent marks shared an identical positive, non-sentinel pulse measurement at **7/7** disputed gaps versus **3/20** other gaps in these calls. The measurements could have been copied. Their agreement tells us about the annotations, not how many sounds the whale made.

[#169](https://github.com/DenisSergeevitch/whales2human/pull/169) showed a forecast could enter the sample through a tiny interval. To test this here I took all **3,185** marks on the selected tags before history formation. There were 61 positive gaps below 8 µs, spread across 39 calls and eight dates. Of 37 uniquely linked to S01, 26 reproduced its whole vector on removal, one matched unedited and ten did neither. Two lacked a unique link. I retained the original timestamps and durations of the calls, then rebuilt eligibility and all histories.

- Editing only the 26 calls supported by the second vector left all 367 histories and gave −0.008347 under either clock.
- Editing all 39 calls added four targets if other mark times were preserved (371 cases, −0.013595), or two if intervals were deleted (369, −0.008262). All original histories remained. This is a stress test, especially for the calls without support from S01.

## RD-04 · Could a mixture of decisions change the result?

[Plan](https://github.com/abarsegov/whales2human/blob/3c7705a12eefdc6382de8c7f3cadb4b37813e11a/experiments/opening-range-plan.md) · [Program](opening_range.py) · [Output](rd4.txt)

One recording had 23 disputed positions, above RD-03’s predeclared limit of 18 for a direct search. I recorded that stop and froze a second algorithm. The rule uses only the last two measurable calls of each role. Once two partial histories have the same last two per role, the same usability and values, and the same number scored, each future choice adds the same score and count to both. So it suffices to keep both extremes of their totals and count how many choices reached that state. Disqualified but measurable calls still block selection. Across recordings I added totals for each possible count before dividing.

| Cases | What changed | Worst mean gain | Best mean gain |
| ---: | --- | ---: | ---: |
| 367 | Retain other mark times | −0.022292 | −0.005711 |
| 371 | Retain other mark times | −0.030965 | −0.010987 |
| 367 | Delete intervals | −0.022292 | −0.005564 |
| 369 | Delete intervals | −0.022131 | **−0.005494** |
| 159 | Exclude 2 March 2015, either clock | −0.002401 | −0.002205 |

All 2⁶¹ choices are accounted for under each clock, 2²⁵ after the date exclusion. These are counts of editing possibilities on the same recordings. I checked direct enumeration of 574 local choices across 156 recording groups and 48 fixed challenges in the larger group per clock. Counts, extrema on the small groups, individual scores in the large group and the all/none/S01-supported endpoints agreed.

**Conclusion.** A bad input can dominate a loss and even change the sample. None of these edits makes the quarter-change rule outperform repetition. This finding concerns one coefficient and one outcome conditional on a measurable opening. It does not rule out other relations between whales. The surrounding waveform of 1384 is a useful check on alignment. Physical click count, individual identity, reception and intent remain unresolved.

## Replay

From the experiments directory at this commit, set **ROOT** to a local data directory. Python 3.12.14, NumPy 2.3.5, SciPy 1.16.3 and openpyxl 3.1.5. The first script needs audio. The other three run without it. The range script reuses the earlier code, so keep all four scripts together. The linked plans give SHA-256 values, origins and tolerances. Keep data local.

| Under ROOT | Original |
| --- | --- |
| alternate/assayag.csv | [S19A by Assayag, Gero, Paradise and Diamant](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv) |
| S01/sperm-whale-dialogues.csv | [S01 by Sharma et al., Project CETI and DSWP](https://github.com/Project-CETI/sw-combinatoriality/tree/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data) |
| alternate/Shane_Annotations.xlsx | [S81A from Shane Gero and the Dominica Sperm Whale Project](https://drive.google.com/file/d/1inSyh4nKBb7OMDxmoIfLDGprkYoWH37f/view) |
| S07/1.wav through S07/1501.wav | [WhAM by Paradise et al., recorded by DSWP](https://huggingface.co/datasets/orrp/DSWP/tree/a2e5d6dd02fc60343e1288c33314e14e8b7aa5be), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Computed alignment diagnostics only |
| hf7.json | [S07 revision metadata with file hashes](https://huggingface.co/api/datasets/orrp/DSWP/revision/a2e5d6dd02fc60343e1288c33314e14e8b7aa5be?blobs=true) |

Use the [Dominica ledger](galapagos-ocean/extensions/SOURCES.md#dominica), including the Jacobs et al. motion screens, with original LF file endings. These files are in this branch. Use a checkout with automatic line-ending conversion off for the CSV hash checks.

```sh
LEDGER=galapagos-ocean/extensions/dominica
python -I opening_audio.py "$ROOT"
python -I opening_repair.py "$ROOT" "$LEDGER"
python -I opening_reselect.py "$ROOT" "$LEDGER"
python -I opening_range.py "$ROOT" "$LEDGER"
```
