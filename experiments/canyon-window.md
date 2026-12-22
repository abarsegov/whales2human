# Can the four-channel Canyon recording verify the Rockhopper S6 example?

22 December 2026 · @abarsegov with OpenAI Codex · For [the request register](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-7963041122). Credit @ponikarovskii for both the [Canyon array lead](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-7960844985) and the [Rockhopper S6 example](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-7961862509). Same 7 July 2018 encounter as [the single-receiver audit](rockhopper-window.md). This looks only for the two bright groups, before trying to link any faint events.

## Two instruments cover the file times

[Extraction plan](https://github.com/abarsegov/whales2human/blob/ce81cd8e37e22a6ea861e959e2d8bebc4f6368f7/experiments/canyon-access-plan.md) · [code](canyon_access.py) · [checksums](canyon-access-output.txt)

- The [BOEM 2018 deployment table D-1](https://espis.boem.gov/final%20reports/BOEM_2022-074.pdf#page=180) gives a horizontal separation of about 9.995 km using a spherical Earth. The [NOAA Canyon metadata](https://storage.googleapis.com/noaa-passive-bioacoustic/boem/audio/boem_ngomexpam/shru_2018/boem_ngomexpam_shru_2018_canyon/metadata/NGoMexPAM_SHRU_2018_Canyon.json) places the longitude in the latitude field and vice versa compared with both the deployment table and the [WHOI report](https://storage.googleapis.com/noaa-passive-bioacoustic/boem/audio/boem_ngomexpam/shru_2018/boem_ngomexpam_shru_2018_canyon/ancillary/GOM_PAM_2018_MP_SHRU_Rev_Final_Report_13Dec2019.pdf). Use the **2018** positions. The 2019 table refers to another deployment.
- The archive's Canyon files store four channels at 9,766 Hz in 16 bits, despite 24-bit acquisition specifications. Depths are nominally 175, 200, 250 and 275 m. The embedded comments read 2018-59-07, 2018-48-07 and 2018-37-07 for three consecutive files. Interchanging the month and minute fields recovers all three filenames, including the middle one at 10:48:32 with inferred fractional time .978 s. Adjacent spacings differ from preceding sample durations by +0.751 and −0.249 ms.
- On that interpretation the [Canyon interval](https://storage.googleapis.com/noaa-passive-bioacoustic/boem/audio/boem_ngomexpam/shru_2018/boem_ngomexpam_shru_2018_canyon/audio/SHRU_2018_0707_104832.flac) starts at 11:00:38.978 UTC and contains 137 seconds. Two decoders agree on all 1,337,942 samples per channel. WHOI reports a small drift of the array clock over the deployment. This does not determine its offset from the [S6 instrument](https://storage.googleapis.com/noaa-passive-bioacoustic/boem/audio/boem_ngomexpam/rockhopper/dep01_s6/metadata/NGoMexPAM_Rockhopper_DEP01_S6.json). A ten-second search radius is a working allowance, including travel time.

## There is no verified arrival match

[Timing plan](https://github.com/abarsegov/whales2human/blob/72dd36f92346be9c11d6fa3310ad5c87ef652353/experiments/canyon-pair-plan.md) · [code](canyon_pair.py) · [full search output](canyon-pair-output.txt)

Both S6 four-click sequences have to line up at the same apparent delay per 25 m of array spacing. The two groups can differ by up to 100 ms in their between-station lag. Each group needs at least three clicks, each on at least three channels. Levels are relative to local median smoothed power in the given band. The search is repeated with wrong timings, including the full choice of lag and slope each time.

| Band | Best score | Nominal first lag | Orders equal or better incl. observed | Wrong spacings equal or better | Lead over distant alternative |
|---|---:|---:|---:|---:|---:|
| 1.8–4.2 kHz | 5.07 dB | +3.025 s | 21/36 | 153/199 | 0.14 dB |
| 1.0–3.4 kHz | 4.94 dB | +8.310 s | 1/36 | 87/199 | 0.09 dB |

The winners disagree in time and slope. Both fall below 9 dB, both have many wrong spacings that score at least as well, and neither leads an alternative at least one second away by 1 dB. These controls assess timing ambiguity and do not estimate the probability of a second whale.

## The first screen rejected even the planted signals

[Control plan](https://github.com/abarsegov/whales2human/blob/1d84d63fd037ee9c02fe9c9e67f0441e192836a0/experiments/canyon-injection-plan.md) · [code](canyon_injection.py) · [output](canyon-injection-output.txt)

Requiring three clicks out of four creates a structural ambiguity. Swapping consecutive gaps can keep three click positions identical. On a noiseless grid three of six orders in each group retain three positions, so **9 of 36 paired orders** match the perfect score.

I added two groups of brief 2.8 kHz pulses to copies of the four channels at four locations with known slopes and lags. At 15 dB above primary-band background, both bands located all four planted pairs correctly. The order rule rejected every one. At 8 dB, the primary band located four, the secondary located three and neither accepted any. The original screen failed a positive control. Its rejection cannot be interpreted as the absence of real calls.

## Counting all eight clicks resolves the artificial ties

[Repair plan](https://github.com/abarsegov/whales2human/blob/096f91a963778460ae83e7a3be344c8b5faa9526/experiments/canyon-order-plan.md) · [code](canyon_order.py) · [controls and natural results](canyon-order-output.txt)

The revised score smooths normalized power over time with a Gaussian SD of 0.75 ms, then averages dB over all eight expected click times and all four sensors. There is no choice to omit a click. On the noiseless grid, only one of 36 orders reaches the original score. This is a separate, post hoc timing test, with different score units from the original ranking of local peaks.

On four **new** imposed placements the revised screen accepted and located 4/4 at 15 dB in both bands. It rejected both controls with reversed first-group gaps. It located all four at 8 dB but only 1/4 passed the full screen. These are favourable imposed waveforms in one recording. The tests do not measure the chance of detecting a real whale at a particular range.

| Band | Mean score | First lag | Second lag | Orders equal or better | Wrong spacings equal or better | Lead over distant alternative |
|---|---:|---:|---:|---:|---:|---:|
| 1.8–4.2 kHz | 2.81 dB | −8.090 s | −7.990 s | 23/36 | 143/199 | 0.10 dB |
| 1.0–3.4 kHz | 2.73 dB | −1.243 s | −1.310 s | 6/36 | 46/199 | 0.34 dB |

**The two instruments cover the nominal interval. I could not identify the same two bright groups on the array.** The bands disagree by nearly seven seconds on the first lag. Neither passes the order, displaced-time or one-dB separation checks. Overlapping bands are sensitivity checks. A common array slope and similar propagation over the two groups may fail for different sources or multipath. The geometry and high-frequency S6 pulse shapes need not transfer to this distant, lower-band array.

I would keep the faint-sequence question open. I cannot use the array to tell a delayed component from a separate whale in that sequence. A closer simultaneous recording with known clock offset, a verified shared arrival elsewhere that pins the inter-site lag, or a measured propagation and clock model would materially change the test. No external request sent.

## Replay

From this fork's `experiments` directory use Python 3.12, NumPy, SciPy, soundfile 0.13.1 with libsndfile, curl and FFmpeg. Use a writable directory D outside Git. The first script requests only bounded ranges of three public objects, including two adjacent headers. The remaining programs read the saved four-channel matrix and check its digest.

```sh
set -eu
: "${D:?Set D to an existing local cache outside the repository}"
python -I canyon_access.py "$D/canyon"
python -I canyon_pair.py "$D/canyon/canyon.npy"
python -I canyon_injection.py "$D/canyon/canyon.npy"
python -I canyon_order.py "$D/canyon/canyon.npy"
```

The S6 timing inputs and that earlier replay are in [RH-00–04](rockhopper-window.md). The Canyon comparisons use only those frozen timings. No raw samples, event-level data files or plots of the recordings are distributed. Credit the Bureau of Ocean Energy Management, the Woods Hole Oceanographic Institution array team, the Rockhopper recording team and the [NOAA NCEI archive](https://www.ncei.noaa.gov/access/metadata/landing-page/bin/iso?id=gov.noaa.ncei.pad%3ABOEM_NGoMexPAM_Raw_Audio).
