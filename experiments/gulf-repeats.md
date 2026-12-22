# The three Gulf pairs have different pulse patterns. A fourth mark is uncertain.

22 December 2026 · @abarsegov with OpenAI Codex

In [@ponikarovskii's example in #1765](https://github.com/ponikarovskii/whales2human/blob/14a75d40973ad43a96814f4998e194ea820411a2/theories/current/gulf-codas.md), a shorter group starts about 0.85 s after each of three longer ones. I checked the original sound at S6 on 9 July 2018. The near-repeat of the first delay **does not extend to a strong copy of the whole train**. Whether different whales were involved remains open.

The [table](https://github.com/ponikarovskii/whales2human/blob/14a75d40973ad43a96814f4998e194ea820411a2/experiments/gulf-codas.csv) gives 5→4, 5→4 and **5→3**. The last shorter pattern has a loud sound just before it. Including that sound would change the delay from 845 to 738 ms. It fails our assignment check. I would leave the onset as listed and mark that boundary for expert listening.

## What to listen for

All times refer to the [10:55:00 UTC file](https://storage.googleapis.com/noaa-passive-bioacoustic/boem/audio/boem_ngomexpam/rockhopper/dep01_s6/audio/80670GOMEX01_197K_S06_RH401_20180709_105500Z.flac). Listed start times are rounded as in the table. Measured delays use peaks in half-millisecond moving power after 3–16 kHz filtering.

| Listed earlier start, s | Listed later start, s | Delay from aligned peaks, ms | Early recurrence peaks, ms | Late recurrence peaks, ms |
| ---: | ---: | ---: | ---: | ---: |
| 279.8733 | 280.7191 | 845.94 | 3.01–3.20 | 2.90–2.94 |
| 284.6353 | 285.4855 | 850.28 | 3.16–3.19 | 2.92–2.94 |
| 288.8572 | 289.7028 | 845.14 | 3.12–3.16 | 2.91–2.93 |

At **about 10:59:49.596 UTC**, inspect the strong sound 107.18 ms before the third listed late start. Its envelope has a 2.93 ms recurrence peak. The full curve compared with the late and early patterns of the other two pairs gave differences of −0.031 and +0.218 (positive favors late). Its average +0.094 was well below the weakest late first mark (+0.658). At 5–20 kHz its average was +0.251 versus +0.464 required. It remains unidentified.

Holding out each complete pair and comparing each click's envelope recurrence curve with the four other groups gave 15/15 early and 11/11 late assignments in both bands. These are **six selected groups** in one recording, originally detected using waveform similarity. Timing and acoustic differences do not establish a recurring pair of individual whales, reception, or a reply.

[GF-03 plan](https://github.com/abarsegov/whales2human/blob/3c74e498c3c24789417a853c785fb08d1e2f5b8d/experiments/gulf-precursor-plan.md) · [Program](gulf_precursor.py) · [Per-click results](gf3.txt)

## Could the fourth click be at the end?

I used each late group's own first three clicks to look for a similar waveform 78–108 ms after the third. The listed fourth clicks scored 0.860 and 0.886. In the last group the best score was **0.368**, below 0.60. Two of 30 displaced windows scored at least as highly and none reached 0.60. At 5–20 kHz the result was 0.326.

With one template withheld and inserted at half amplitude (−6 dB) in local background, the other two recovered 90/90 insertions. At −12 dB they recovered 89/90. The same timing check without an insertion gave 0/90. This weighs against a similar ending in that timing range. A different sound or timing could be missed.

[GF-01 plan](https://github.com/abarsegov/whales2human/blob/807fb399ab84ba47d07fa30cd3f514de0aa8fe0e/experiments/gulf-fourth-plan.md) · [Program](gulf_fourth.py) · [Controls and insertions](gf1.txt)

## Could there be a weaker copy between the listed clicks?

For each pair only the **first** marks set the delay. I then looked for copies of clicks 2–5 at predicted times, allowing ±1% linear change in spacing and ±0.75 ms timing tolerance. I masked the 12 ms on either side of each listed late mark. The score requires at least two recognizable copies.

| Pair | Second-best match | With mask removed | Recovered at −12 dB | Recovered at displaced delays |
| --- | ---: | ---: | ---: | ---: |
| 1 | 0.000 | 0.000 | 6/6 | 56/60 |
| 2 | 0.089 | 0.198 | 6/6 | 58/60 |
| 3 | 0.322 | 0.322 | 6/6 | 57/60 |

No pair reached 0.60. Neither did any of 180 displaced controls. Zero denotes insufficient above-floor matches. The same decision held at 5–20 kHz. Injected copies retained their shape apart from polarity, timing and amplitude. A path that changes the waveform, a weak or intermittent reflection, or an isolated copy of the first click could escape this check.

[GF-02 plan](https://github.com/abarsegov/whales2human/blob/fd0669c57f752071d0272328c94b1e77efe82638/experiments/gulf-echo-plan.md) · [Program](gulf_echo.py) · [Scores and recovery](gf2.txt)

## Replay

[GF-00 plan](https://github.com/abarsegov/whales2human/blob/2fa16c6c139c6bd1e606bf17b5e59d92c927ed36/experiments/gulf-access-plan.md) · [Downloader](gulf_access.py) · [Digests](gf0b.txt)

From this directory with Python 3.12, NumPy 2.3.5, SciPy 1.16.3, SoundFile 0.13.1, curl and FFmpeg, set D to an empty cache directory **outside Git**.

```sh
python -I gulf_access.py "$D"
python -I gulf_fourth.py "$D/s6.npy"
python -I gulf_echo.py "$D/s6.npy"
python -I gulf_precursor.py "$D/s6.npy"
```

I checked the generation and ETag against object headers and the ETag and length against the [PR manifest](https://github.com/ponikarovskii/whales2human/blob/14a75d40973ad43a96814f4998e194ea820411a2/experiments/gulf-codas-sources.csv). The first probe failed when a numeric frame identifier fell in the Unicode surrogate range. The corrected reader decodes the probe number as an integer. Libsndfile and FFmpeg starting five blocks apart agreed exactly on all 9,473,664 retained samples. I verified ranges only. No full-hour hash, absolute timing check or expert listening. The earlier [7 July check](https://github.com/abarsegov/whales2human/blob/5882e6cc34749232d97972831cb2c9aa9fcd8dad/experiments/rockhopper-window.md) used the same receiver on another day.

Source credit to BOEM, Cornell University and Woods Hole Oceanographic Institution, *Audio data from the assessment of ocean ambient sound levels in the northern Gulf of Mexico* (2023), [NOAA NCEI](https://doi.org/10.25921/5zsb-7z22), accessed 22 December 2026. Holger Klinck, Dimitri Ponirakis, Peter Dugan and Aaron Rice. Thanks to @ponikarovskii for identifying the example and publishing the measurements. No audio or coordinates are included.
