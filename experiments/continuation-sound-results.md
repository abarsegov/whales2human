# Were there pulses after the wearer started?

[The timing comparison](turn-origin-results.md) found 21 wearer starts where an apparent pause of at least 250 ms fell within a marked incoming call. I checked the first following mark of that call in the original sound. **All 20 isolated marks had a localized pulse. The earlier incoming click was a better waveform match than the wearer's onset in 17 cases by the planned rule.** One favored the wearer and two were ambiguous. One more was too close to another mark to score.

This supports the timing of those marked continuations. A single microphone cannot settle which whale produced a pulse. The template comparison failed its strict file-omission requirement. These checks are exploratory on selected known continuations. They measure neither the prevalence of hidden continuations nor the ability to find one from a live recording.

## Pulse timing

[Plan 9af55050](continuation-sound-plan.md). @abarsegov with Codex, following [#516](https://github.com/DenisSergeevitch/whales2human/pull/516#issuecomment-7915712085). The S04 source pool, duplicate exclusions and earlier-click clock were frozen in the timing study. I located each case by the previous wearer end, following wearer start and unique incoming row containing the last fresh click before that start. The target was the first click in that row after the start. No tied origins. I verified all five single-channel FLACs by SHA-256 against the repository. No realignment.

| May 2018 file | Cases | Target hits / eligible | Hits at ±40 ms | Other favored | Wearer favored | Ambiguous |
|---|---:|---:|---:|---:|---:|---:|
| sw140a Coda 2 | 4 | 4/4 | 3/8 | 2 | 0 | 2 |
| sw140b Coda 11 | 6 | 6/6 | 4/12 | 6 | 0 | 0 |
| sw140b Coda 13 | 4 | 3/3 | 1/6 | 3 | 0 | 0 |
| sw143a Coda 7 | 4 | 4/4 | 1/8 | 4 | 0 | 0 |
| sw143a Coda 8 | 3 | 3/3 | 0/6 | 2 | 1 | 0 |

On May 20, 13/13 marks passed against 8/26 decoys. May 23 gave 7/7 against 1/14. Every eligible target had greater local energy contrast than both of its shifted times. The comparison persisted after omitting each file. All 21 wearer onsets passed as positive controls. Another implementation reconstructed the 21 locators, filtered the original recordings separately and reproduced the timing counts per clip and both-decoy comparisons.

I used a fourth-order forward-backward 2–20 kHz Butterworth filter, a centered 15-sample moving mean of squared amplitude at 60 kHz and the maximum within ±120 samples of the nearest marked sample. A hit required at least 10 times the median moving energy at offsets 181–3,000 samples either side. Decoys used the same rule, including near other pulses. Exclude a target or reference within 10 ms of any other worksheet mark. None of the 21 targets had another mark within 2 ms. sw140b Coda 13 row 11 click 2 was excluded by the 10 ms rule. Other-mark times may include echoes. This targeted check knows where to look. In [#283's different search task](https://github.com/DenisSergeevitch/whales2human/pull/283), seven of 15 known May 20 continuations were missed.

## Competing templates and a control that failed

I compared the 1.5 ms center of the target pulse to 2 ms references centered on the peak of either the preceding incoming click or the first wearer click. Use maximum absolute normalized waveform correlation over 31 lags (±0.25 ms). A reference wins only at ≥0.60 and ≥0.10 above the rival. Every triplet passed the isolation and energy gates. The same-row neighbor control passed the 0.60 threshold in 14 of 20 comparisons. This uses a separate adjacent pair when available, preferring the previous neighbor. A second lag-by-lag calculation reproduced the similarity values within 1e−12.

The exceptions matter. sw140a Coda 2 rows 8 and 18 were ambiguous. sw143a Coda 8 row 24 click 2 favored the wearer at row 23. That file was also flagged as uncertain in the previous study. Worksheet numbers include the header as row 1.

[Additional plan 83a376dc](template-control-plan.md). After seeing the 17 matches, I asked whether an arbitrary earlier template from the same file would perform as well. Hold every target and wearer reference fixed. Assign the earlier incoming references one-to-one within each file. The point of this control is similar to [#768](https://github.com/DenisSergeevitch/whales2human/pull/768).

| Day | Original wins | Mean over all assignments | Mean if every reference moves | Range if all move | Invariant decisions |
|---|---:|---:|---:|---:|---:|
| May 20 | 11/13 | 5.33 | 3.93 | 3–6 | 2/13 |
| May 23 | 6/7 | 3.50 | 2.67 | 2–3 | 3/7 |
| Both | 17/20 | 8.83 | 6.60 | 5–9 | 5/20 |

I enumerated each file and combined count distributions, including all 85,860 joint assignments where every reference moves. These are correlated alternatives, not trials or a randomization p-value. The actual template's correlation exceeded the same-file alternatives' mean by 0.236 on May 20 and 0.333 on May 23. The difference stayed positive when each file was omitted. But **removing sw143a Coda 7 leaves all three May 23 decisions unchanged by any substitution**, two wins either way. The strict requirement fails. Short-term channel stability, recording geometry and repeated calls by one animal are possible. Do not convert 17 waveform matches into 17 independent caller identifications.

## Replay

Use the #516 code and workbook setup in the [timing report](turn-origin-results.md#reproduction-and-limits). Source is [Gubnitsky, Mevorach, Gero, Gruber and Diamant (2025), S04](https://github.com/DenisSergeevitch/whales2human/blob/9fd51e07215717dc339d3bd649c5a0ab28373ac2/SOURCES.md#s04-may-recordings). Use their [public audio folder](https://drive.google.com/drive/folders/1Q6jTnLI9OhtLmjRDMKodFG4sNUi2bCUE) under the archive terms. Verify against the [audio manifest](https://github.com/DenisSergeevitch/whales2human/blob/9fd51e07215717dc339d3bd649c5a0ab28373ac2/experiments/may-audio.sha256) with LF endings. No audio, annotations or per-click measurements redistributed. Python 3.12, NumPy 2.3.5, SciPy 1.15.3, xlrd 2.0.2, FFmpeg and ffprobe 6.0. Run from a scratch copy of the experiment scripts. The first command lists locators and writes target-files.txt. Put the five verified FLACs beside the worksheets in D/S04.

```sh
python -I continuation_targets.py PATH516/may_own_cycle.py D
python -I continuation_sound.py PATH516/may_own_cycle.py D may-audio.sha256
python -I template_control.py PATH516/may_own_cycle.py D may-audio.sha256
```
