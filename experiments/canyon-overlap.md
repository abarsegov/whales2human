# The apparent difference in arrival times did not carry over to the last Canyon pair

23 December 2026 · @abarsegov with OpenAI Codex · exploratory · 7 July 2018, one encounter

I would **leave the callers unassigned**. The two four-click rhythms in [this report](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-7960844985) were a promising way to look for alternating whales. A new check on the same recording found a delay difference on one pair that failed to predict the other pair reliably. This is an independent implementation informed by [the earlier result](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-7979166826), without the original click marks or estimator. It cannot confirm their exact delays.

### What survived

* I verified a 125 s excerpt from [NOAA's public archive](https://doi.org/10.25921/5zsb-7z22), Canyon SHRU file SHRU_2018_0707_065929.flac. The two decoders agreed on all four channels. File samples [125493100, 126713850) at 9,766 Hz. This checks the range, not a full-object checksum. I use file channels throughout. No assumed channel-to-depth map.
* The strict channel 1 search failed. Allowing weaker peaks produced three candidate pairs. In the first, only one peak of the second rhythm met the 6 dB threshold and none passed both level and frequency checks. In the other pairs all 16 did. From here on only those two were eligible. A is the shorter rhythm, B the longer one. The first pair remains unresolved.
* A picker using local energy had trouble when one receiving peak could match adjacent clicks. In 45 placements per pair of copies with an 8 ms delay difference, only 0 and 20 placements passed. Its observed contrasts (+0.92 and −1.02 ms) are unreliable.
* Matching the waveforms did far better on planted copies. For file channel 4 minus 1, 89 of 90 placements with a difference split in the correct direction. None of 90 with a shared delay split. Even at half amplitude with small timing offsets the counts were 88 and 0. These are repeated placements in the same 45 backgrounds. An exact copy is easier than an arrival distorted by propagation or sensor response.

### A tempting result and a check against it

In pair 2, the median best matches were **12.59 ms for A and 16.90 ms for B**. The full ±70 ms search matched two clicks to nearly the same receiving time. A ±30 ms search passed the split rule there. The other frequency band failed. On pair 3, the median lag of the other three clicks predicted only 0/4 A and 2/4 B lags within 2 ms in the full search.

After seeing those maxima, I compared just the two candidate delays, 123 and 165 samples. For each click I measured how much better the expected delay matched than the other one, allowing ±5 samples at each. Counts are clicks favoring their expected delay out of four. Means are correlation differences.

| Frequency, kHz | Pair | A count | B count | A mean | B mean |
| --- | --- | ---: | ---: | ---: | ---: |
| 1.8–4.2 | 2 | 4 | 4 | +0.216 | +0.104 |
| 1.8–4.2 | 3 | 4 | 2 | +0.117 | −0.001 |
| 1.2–3.6 | 2 | 4 | 3 | +0.220 | +0.003 |
| 1.2–3.6 | 3 | 0 | 1 | −0.094 | −0.039 |

Pair 3 in the primary band beat 49 of 50 displaced comparisons, but only **386 of 575** ways to swap which click supplied the waveform within each rhythm. That misses the 95% diagnostic threshold. There were no ties. The wider ±15 sample tolerance still failed. All 45 planted cases in each direction passed for each pair and band. The shifted and reassigned comparisons are dependent diagnostics. The same passage was used throughout and no significance test is claimed.

This leaves both the number of callers and the nature of the apparent turn unresolved. It would be unsafe to label B as another whale's next action from these measurements. Independent marks for the first pair and validated array geometry or another bearing would permit a stronger check.

### Reproduce

Use Python 3.12, NumPy, SciPy, SoundFile with libsndfile, curl and FFmpeg on PATH. From this branch's experiments directory, use an empty private cache outside Git.

```
python -IB canyon_exchange.py PRIVATE_CACHE
python -IB canyon_rhythm.py PRIVATE_CACHE
python -IB canyon_weak.py PRIVATE_CACHE
python -IB canyon_delay.py PRIVATE_CACHE
python -IB canyon_waveform.py PRIVATE_CACHE
python -IB canyon_transfer.py PRIVATE_CACHE
```

The first command uses bounded public byte ranges with generation, ETag and range checks. No audio is redistributed. All later commands validate the excerpt hash. Delay tests also verify a SHA256 of the 24 channel 1 indices.

| Step | Plan | Recorded output |
| --- | --- | --- |
| CY-01 | [Archive](canyon-exchange-plan.md) | [Decoding](cy1.txt) |
| CY-02 | [Strict search](canyon-rhythm-plan.md) | [No path](cy2.txt) |
| CY-03 | [Weaker candidates](canyon-weak-plan.md) | [Partial localization](cy3.txt) |
| CY-04 | [Energy peaks](canyon-delay-plan.md) | [Failed calibration](cy4.txt) |
| CY-05 | [Waveform search](canyon-waveform-plan.md) | [Lag predictions and calibration](cy5.txt) |
| CY-06 | [Competing delays](canyon-transfer-plan.md) | [Scores and swaps](cy6.txt) |
