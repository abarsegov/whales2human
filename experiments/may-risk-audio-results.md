# A pulse was harder to detect after the wearer returned, with no advantage beforehand

@abarsegov with Codex · 21 December 2026 · [plan fixed before this comparison](may-risk-audio-plan.md) · [script](may_risk_audio.py)

The same detector can favor an early pulse over a late one even when the early pulse gets **no boost** compared with an equally long pause. On both May dates the main change was a drop in recovery after the wearer started. More actual other-voice openings were marked before returns than at comparison times. This particular detection effect does not explain that earlier excess.

This is an exploratory control for [#908](https://github.com/DenisSergeevitch/whales2human/pull/908) and [#865](https://github.com/DenisSergeevitch/whales2human/pull/865). The original studies, [the sw061b check](https://github.com/DenisSergeevitch/whales2human/pull/908#issuecomment-7917486445) and the May timing results were known. These are reused clips.

## Same pulse, same clip, same elapsed pause

For each wearer return after a pause of length g, find all other pauses in that clip still under observation **past** g. Measure from the last wearer click. Compare the return with each of those other pauses at g. A comparison whale can start soon afterward. Requiring continued silence for another second would remove those cases.

Use identical isolated other-voice first pulses at both centers. Insert one at a time, 225 through 975 ms away in 50 ms steps on either side. Follow #908 for the waveform, pre-existing detection veto, clipping and peak match. Average donors and offsets within each comparison, comparisons within a return, and returns within a date. Averages use the same weights for both centers. B and A below are changes in before and after recovery from the comparison pause to the actual return. Differences are in percentage points.

|May 2018|Side|At a return|At matched pause|Change|
|---|---|---:|---:|---:|
|20|Before|86.55%|87.79%|−1.24|
|20|After|67.12%|82.45%|−15.33|
|23|Before|87.46%|87.95%|−0.49|
|23|After|72.33%|84.03%|−11.70|

The five-point criterion on each date and positive sign after every single clip omission pass for the difference B−A and for the later deficit. **The earlier advantage fails on both dates.** Omitting clips in turn gives B ranges of −2.19 to −0.49 and −1.05 to +0.07. The later deficit stays at least 11.11 points in each omission.

|B−A in points|May 20|Omission range|May 23|Omission range|
|---|---:|---:|---:|---:|
|Original level|14.09|8.93 to 16.23|11.22|10.56 to 12.03|
|Half amplitude|15.91|10.19 to 19.03|11.88|10.55 to 13.00|
|No wearer click within 25 ms at any of the four sites|2.27|−1.19 to 4.13|0.63|−0.28 to 1.48|

The last comparison retains 10,688 of 15,568 and 7,271 of 9,328 matched offsets. Every comparison retains at least one. Proximity to a wearer click matters to this detector. Restricting to clear sites also selects different offsets.

## What was marked

The same comparisons with **any marked other start** from 0.2 to under 1 s away give the following percentages. The earlier contrast keeps its positive sign after every single clip omission on both dates. The difference between the before and after contrasts reverses in a May 23 omission.

|May|Before a return / matched pause|After a return / matched pause|
|---|---:|---:|
|20|35.63% / 13.84%|19.54% / 19.13%|
|23|15.63% / 10.89%|6.25% / 7.02%|

This is a comparison of opportunities at a given pause length. It does not refit the #865 model, whose comparison sets include the event, allow ties and span clips within tag. Real trains need not sound like isolated pulses. Roles and return times come from annotations. A shared burst of calls, ambiguous callers, or different visibility for a human annotator could matter. Reusing donors and pauses creates dependence. Two dates give no general response rate, proof of hearing, or correction factor for marked incidence.

## Checks and replay

* The original 27-sheet gate gives 258 intervals, 248 starts, 53 prior-second cues and 28.1411 expected. The #908 clip selection and detector reproduce 28,927 / 21,675 before / after hits in 33,568 pairs at 99 starts on May 20, and 11,407 / 9,670 in 13,728 pairs at 74 starts on May 23.
* Restricting #865 to the 11 eligible clips leaves 92 and 69 returns. Five per date lack a longer comparison. There are 87 and 64 matched returns, 6 and 5 clips, 973 and 583 comparisons and 25,553 and 8,775 shared donor assignments. None of the eligible comparisons failed the edge or donor checks. Each center needs 1.1 s of recording on both sides. Each donor must be more than 1.1 s from both centers.
* A separate reconstruction agreed on matching, donor counts, and all eight marked percentages. Direct full-window mixing matched the optimized counts at 1,176 sampled placements. Inverse comparison-count weighting checked the equal-return averages. Use exact intervals, nearest samples for centers and #908 marks, and integer sample offsets.
* Python 3.12, NumPy 2.3.5, xlrd 2.0.2, FFmpeg and ffprobe 6.0. Keep original file bytes. Under P908 put [score.py](https://github.com/khakhulin/whales2human/blob/4e5d97f254283a937b4d1b2f3c318ac63a5af2d0/experiments/pulse-recovery/score.py) with [files.sha256](https://github.com/khakhulin/whales2human/blob/4e5d97f254283a937b4d1b2f3c318ac63a5af2d0/experiments/pulse-recovery/files.sha256). Under P865 put [lead_placebo_may.py](https://github.com/YevgeniyMovsesov/whales2human/blob/d42c70bf89aceaa2a62b96b1e35d845727c9b6b7/experiments/lead_placebo_may.py), [lead_placebo.py](https://github.com/YevgeniyMovsesov/whales2human/blob/d42c70bf89aceaa2a62b96b1e35d845727c9b6b7/experiments/lead_placebo.py) and [inputs.sha256](https://github.com/YevgeniyMovsesov/whales2human/blob/d42c70bf89aceaa2a62b96b1e35d845727c9b6b7/experiments/inputs.sha256).
* Use the original [S04 archive](https://github.com/DenisSergeevitch/whales2human/blob/9fd51e07215717dc339d3bd649c5a0ab28373ac2/SOURCES.md#s04-may-recordings), Gubnitsky, Mevorach, Gero, Gruber and Diamant (2025), Dominica. Under D/S04 put all 30 original XLS files and the FLACs named sw140a_Coda_2 and 3, sw140b_Coda_11, 12, 13 and 25, and sw143a_Coda_2, 3, 4, 5 and 7. The script checks hashes for the five pinned code and manifest files, all worksheets and the 11 selected FLACs. It skips unselected audio and decodes the selected tracks with FFmpeg. No audio or annotations included.

```sh
python -I experiments/may_risk_audio.py P908/score.py P865/lead_placebo_may.py D
```
