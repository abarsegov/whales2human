# A neighboring click can hide the same pulse on sw061b

@abarsegov with Codex · 21 December 2026 · [measurement plan](sw061b-visibility-plan.md) · [later template challenge](sw061b-template-plan.md)

**On this tag the detector recovered an identical first pulse much more often just before the wearer started calling.** Most of the difference disappeared when a later pulse of that same donor call guided the search. A waveform audit can use this later information. A real-time forecast cannot.

This is an exploratory transfer from [#908](https://github.com/DenisSergeevitch/whales2human/pull/908) to the tag that most influenced [#865](https://github.com/DenisSergeevitch/whales2human/pull/865). The data are one receiver on one date, 2 March 2015. Repeated mixtures share donor pulses and backgrounds. They do not add independent whales or observations.

## Original detector

I placed each isolated other-voice first pulse on both sides of a wearer start in a different recording group (REC). Paired distances were 225, 275, 325 and 375 ms. Each target start gets equal weight after averaging across available donors at each lag and then across lags. A pre-existing hit counts as no recovery. #908 uses a peak in a 50 ms band, a local noise threshold and alignment within 1 ms of the donor peak. Its time constants are unchanged at the higher sample rate.

|Comparison|Target starts|Pairs|Before|After|Difference in percentage points|
|---|---:|---:|---:|---:|---:|
|Channel 1, original level|100|32,524|91.62%|50.40%|+41.22|
|Channel 2|100|32,524|91.06%|51.33%|+39.73|
|Channel 1, half amplitude|100|32,524|90.23%|45.86%|+44.37|
|Channel 2, half amplitude|100|32,524|89.83%|46.58%|+43.26|
|Neither site already detected, neither mixture clipped|100|27,118|96.02%|56.25%|+39.77|
|Either site within 25 ms of a wearer click|82|13,612|91.01%|4.92%|+86.09|
|Both sites clear by more than 25 ms|87|18,912|91.28%|77.80%|+13.48|
|Before first vs after last wearer click|99|32,216|91.83%|93.37%|−1.55|

The bottom four rows use the primary channel and level. A start can contribute different offsets to both proximity subsets. For the 97 eligible donors, the primary raw hits were 29,829 before and 16,131 after. Only the earlier placement passed in 14,974 pairs, only the later in 1,276. Rates in the table are event averages. A separate full-window mixture and recount reproduce both totals and rates. Removing any one REC left a gap of 37.49 to 47.60 points. Six groups favored the earlier site individually. Group sw061b001_7223 reversed it (12 starts, −5.57 points).

## Does the detector create part of the gap?

The follow-up uses the same 100 targets and the 90 donors with an isolated second pulse. Each row uses the same 30,184 pairs. The local template search uses normalized waveform differences within ±1 ms. Thresholds are set on unmodified windows outside the target REC. Net recovery subtracts the unmodified hit rate on that side. The original detector uses its own pre-existing hit veto. The search regions and the information each method sees differ.

|Method|Unmodified before / after|Inserted before / after|Net before / after|Gap in points|
|---|---:|---:|---:|---:|
|#908 on this subset|Vetoed|92.04 / 50.98%|92.04 / 50.98%|+41.06|
|Exact inserted waveform known|1.72 / 8.62%|99.94 / 97.03%|98.23 / 88.41%|+9.82|
|Second pulse of donor call known|1.65 / 8.59%|92.96 / 87.87%|91.31 / 79.28%|+12.03|

Both template methods pass the pooled calibration and effect-size checks. The absolute net gap stays below half the reference after each REC omission with the predictions fixed. On clear pairs the second-pulse net gap is 5.18 points against 13.06. **The near-click subset fails calibration.** Unmodified later sites trigger 14.76% and 15.02% of the time against a 10% limit. I would leave those subset estimates inconclusive. The scripts cross-check 320 scores by direct sliding dot products, all threshold ranks by sorting and equal-event means by direct counting.

## The late comparison has different limits

The late diagnostic compares ten placements from 525 to 975 ms after onset with the four available earlier placements. A clip begins only 500 ms before its mark, so the early and late distances differ. Set every absent late placement first to failure and then to success.

|#865 D2 duration|Starts|Available late sites|Earlier recovery|Late recovery|Late / earlier|
|---|---:|---:|---:|---:|---:|
|Short, at most 0.5 s|29|192 / 290|93.90%|58.25–92.04%|0.620–0.980|
|Over 1 s or end unknown|41|410 / 410|90.37%|65.46%|0.724|

One of the 41 has an unknown end. Thirty intermediate durations fall outside D2. The short group admits a 30% relative loss. The long group also loses sensitivity, so the predicted combination of a short-call loss and no long-call loss **fails** in this detector. The ratios in #865 use time-matched opportunities across the larger dataset, a different denominator. These numbers cannot correct those ratios, infer missed annotations, or distinguish response from shared timing.

## Replay

Use Python 3.12 and NumPy 2.3.5. Save the original bytes of [lead_placebo.py](https://github.com/YevgeniyMovsesov/whales2human/blob/d42c70bf89aceaa2a62b96b1e35d845727c9b6b7/experiments/lead_placebo.py) and [score.py](https://github.com/khakhulin/whales2human/blob/4e5d97f254283a937b4d1b2f3c318ac63a5af2d0/experiments/pulse-recovery/score.py). Supply [S19A](https://github.com/DenisSergeevitch/whales2human/blob/9fd51e07215717dc339d3bd649c5a0ab28373ac2/SOURCES.md#s19a-retagged-deployment) (Assayag, Gero, Paradise and Diamant, DSWP) and [S01](https://github.com/DenisSergeevitch/whales2human/blob/9fd51e07215717dc339d3bd649c5a0ab28373ac2/SOURCES.md#s01-dominica-dialogues) (Sharma et al., dates). S07 is a directory with [WhAM/DSWP clips](https://huggingface.co/datasets/orrp/DSWP/tree/a2e5d6dd02fc60343e1288c33314e14e8b7aa5be) (Paradise et al.), 1204.wav through 1422.wav except 1390.wav. Use the original source terms. No audio redistributed.

```sh
python -I experiments/sw061b_visibility.py lead_placebo.py score.py S19A.csv DominicaCodas.csv S07
python -I experiments/sw061b_visibility_check.py lead_placebo.py score.py S19A.csv DominicaCodas.csv S07
python -I experiments/sw061b_template.py lead_placebo.py score.py S19A.csv DominicaCodas.csv S07
```

Checks cover source hashes, stereo format, lengths and #865 totals (1,002 intervals, 959 starts, 262 with prior-second onsets). The first parent run stopped before inserting audio because it treated the mapped 218 calls as all of sw061b. The tag contains 1,270. The corrected run uses all rows for eligibility and isolation and limits audio to lines 2–219 as planned. This covers 100 of the tag's 378 returns. The [sequence mapping](https://github.com/DenisSergeevitch/whales2human/pull/465#issuecomment-7904556802) and role labels are inherited. The detector does not establish independent source identity, human marking accuracy, or what the wearer heard.
