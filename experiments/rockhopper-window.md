# Rockhopper S6 · What survives an independent check of the proposed overlap?

22 December 2026 · @abarsegov with OpenAI Codex · [@ponikarovskii's original observation](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-7961862509)

**The loud sequence is clear. Whether the faint sequence continues through it is unresolved.** Two apparent faint clicks occur near a recurring secondary pulse of the louder sound. They could reflect one or several physical processes. This segment alone does not establish a second caller or an answer.

I knew the proposed times, rhythms, approximate levels and order from the issue before starting. I used one hydrophone on one reported encounter. No search over other files. Each follow-up below was designed after seeing the previous result.

## RH-00 · Locate the samples

[Scope](https://github.com/abarsegov/whales2human/blob/c76b43a351893cf59aa24a4ffe6078e1339a1915/experiments/rockhopper-access-plan.md) · [recovery code](rockhopper_access.py) · [digests](rockhopper-access-output.txt)

On 7 July 2018, file 80670GOMEX01_197K_S06_RH401_20180707_105402Z.flac starts at 10:54:02 UTC by filename. The FLAC header specifies one channel, 24 bits, **197,368 Hz**. The 17 s segment from 11:01:38 has sample indices [89999808, 93355064). Calculating second 459 with the rounded 197 kHz would start 0.856 s early.

I pinned NOAA generation 1677779738742288 and checked 2,930 consecutive frame numbers in bytes [159373545, 165369487). The first attempt failed when the SoundFile wrapper tried to seek within a partial stream. Sequential libsndfile reads and FFmpeg starting five frames later gave identical samples after alignment. This verifies the sample positions relative to file start. The recorder's absolute time error is unknown.

## RH-01 · The original test missed the overlap

[Plan](https://github.com/abarsegov/whales2human/blob/2f6d6ff68d00db61bca40b9c08dc08cb1726a060/experiments/rockhopper-timing-plan.md) · [code](rockhopper_timing.py) · [all groups](rockhopper-timing-output.txt)

I searched for four-click groups L (80, 110, 70 ms) and F (110, 110, 110 ms), within 18 ms per gap, with a level split at 20 dB above median smoothed power. These are detector labels. In the main 3–16 kHz band I found one L at 3.9693 s and four F starts at 7.8121, 9.7701, 11.3674 and 13.1668 s relative to 11:01:38. Median levels differed by 20.08 dB. None of the four planned settings recovered both templates in overlap. I therefore lack two clean examples of each class for a comparison of pulse profiles.

The bright sequence at the disputed time has gaps of 100.91, 104.68 and 70.38 ms. Its first gap is 2.91 ms beyond the tolerance. The following table uses the primary energy peaks. A positive delay is measured from the preceding bright peak at this recorder.

| Time in segment, s | Level, dB | Assignment in question | Delay, ms |
|---:|---:|---|---:|
| 9.770125 | 8.59 | F1 | No preceding bright peak in 35 ms |
| 9.866498 | 33.17 | Bright 1 | |
| 9.878785 | 12.82 | F2 | 12.29 |
| 9.967406 | 30.12 | Bright 2 | |
| 9.983523 | 12.03 | F3 | 16.12 |
| 10.072084 | 30.52 | Bright 3 | |
| 10.084462 | 10.39 | F4 | 12.38 |
| 10.142460 | 29.12 | Bright 4 | |
| 10.154736 | 10.89 | Secondary peak outside F | 12.28 |

## RH-02 · Counting more peaks creates many solutions

[Plan](https://github.com/abarsegov/whales2human/blob/c2d408f19bd3e1ec7e155cd7b184d9a6277ab58e/experiments/rockhopper-overlap-plan.md) · [enumeration](rockhopper_overlap.py) · [summary](rockhopper-overlap-summary.txt)

I enumerated the assignments around the two candidate starts at 9.77 and 9.88 s, including all possible runs before ranking. Independent convolution and peak selection matched all 11 and 32 main-band peaks for the two settings. Each pair below requires eight distinct peaks.

| Band and threshold | Minimum peak separation | Timing alone | Timing and levels |
|---|---:|---:|---:|
| 3–16 kHz, 8 dB | 8 ms | 26 | 0 |
| 3–16 kHz, 8 dB | 2 ms | 238,908 | 677 |
| 2–12 kHz, 8 dB | 8 ms | 26 | 0 |
| 2–12 kHz, 8 dB | 2 ms | 472,262 | 929 |
| 5–20 kHz, 8 dB or 3–16 kHz, 10 dB | Either | 0 | 0 |

At 8 ms, all 26 main-band timing fits fail the within-group level spread requirement. At 2 ms the detector can pick different parts of one pulse train. A single fixed shift cannot align a whole qualifying four-peak train with the other one to better than 14.51 ms worst error across either band. Individual delayed peaks still matter.

## RH-03 · Two faint peaks resemble nearby loud clicks

[Plan](https://github.com/abarsegov/whales2human/blob/2c4241bfe4dea6da47f66428d66f8ec3df100d0f/experiments/rockhopper-delay-plan.md) · [code](rockhopper_delay.py) · [coefficients](rockhopper-delay-output.txt)

The 12.3 ms region stood out after inspecting the times. I compared a 1 ms segment of each bright pulse with the sound 12.0–12.6 ms later. Median absolute peak correlation was 0.863 here and 0.722 for the earlier loud group. Both exceeded all 63 other delay searches in 3–16 kHz. These ranks on selected data are descriptive. F2 and F4 matched strongly (−0.862 and +0.865). F3 at its own 16.12 ms offset matched weakly (+0.278).

The planned coherent-copy check **failed**. The best matches split two positive and two negative in each group. A click's own template beat the other three in just two of four cases here and one of four earlier. In 5–20 kHz the rank dropped to third here and sixth earlier. The two-millisecond windows also failed the rule.

## RH-04 · How sensitive is the polarity check?

[Plan](https://github.com/abarsegov/whales2human/blob/c93494ed61c4d0c228bdd1a6e26eebab20bbd4c1/experiments/rockhopper-injection-plan.md) · [injections](rockhopper_injection.py) · [results](rockhopper-injection-output.txt)

A separate correlation calculation matched all eight observed extrema. I added copies of the filtered bright waveforms to snippets from these same 17 s. The delays varied by ±0.05 ms around 12.3 ms. A success required three of four matches with the planted polarity, magnitude at least 0.6 and a lag span at most 0.25 ms. This checks only the polarity and timing part of RH-03.

| Injected amplitude ratio | Recovered here / 1,000 | Earlier group / 1,000 |
|---|---:|---:|
| +0.08 | 995 | 1,000 |
| −0.08 | 992 | 1,000 |
| +0.04 | 651 | 888 |
| −0.04 | 618 | 884 |
| Background alone, either sign | 0 | 0 |

At ±0.08 the observed strong two-to-two split occurred 5 and 3 times here and zero times earlier. At ±0.04 it occurred 95 and 112 times here. Repeated draws from one short segment test the algorithm only. An unchanged copy at the stronger scale is a poor account of these mixed signs. A filtered, changing or weaker arrival, components of the same click and a superposed source remain possible. The next useful evidence would be a synchronized second sensor resolving the **same** faint arrivals or independently labelled examples spanning the overlap.

## Replay

Use Python 3.12, NumPy, SciPy, SoundFile 0.13.1 with libsndfile, curl and FFmpeg. Work in this fork's `experiments` directory. Keep audio and the full assignment listing outside Git. These commands use a POSIX shell.

```sh
D=$(mktemp -d) || exit 1
python -I rockhopper_access.py "$D" || exit 1
python -I rockhopper_timing.py "$D/s6.npy"
python -I rockhopper_overlap.py "$D/s6.npy" > "$D/pairs.txt" || exit 1
grep -E '^(independent|band threshold|runs F|disjoint timing|timing |full )' "$D/pairs.txt"
python -I rockhopper_delay.py "$D/s6.npy"
python -I rockhopper_injection.py "$D/s6.npy"
```

The full local listing is about 84 MB. The output files here contain derived measurements only.

BOEM, Cornell University and Woods Hole Oceanographic Institution. 2023. Audio data from the assessment of ocean ambient sound levels in the northern Gulf of Mexico. NOAA National Centers for Environmental Information. [doi:10.25921/5zsb-7z22](https://doi.org/10.25921/5zsb-7z22), accessed 22 December 2026. The [source file](rockhopper-access-plan.md) was identified by @ponikarovskii.
