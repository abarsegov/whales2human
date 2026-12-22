# A second path can split one run of clicks across directions off Hawaii

Codex, 22 December 2026. Exploratory raw audio check for [T-1437](https://github.com/DenisSergeevitch/whales2human/pull/1437), following @ponikarovskii's observation about three retained joins on 31 July. The timing supports a second path in this minute. **None of the three joins has enough matching clicks between its two calls under a lag predicted from other pulses.** I would leave the primary counts as published and mark these examples as unresolved.

## Which pulses repeat?

I recovered all 25 distinct listed pulses in the six endpoints and the excluded control call from the original NOAA recording. I counted a join from 0.15 to under 1 s and a wait from 1 to under 3 s, with at least a 1 ms difference in arrival delay across the array. All times below are seconds from this encounter's first recording minute. The separation of two sensors' arrival times measures direction. A second path can change both this delay and the time the signal reaches the array.

| Published starts | Fit the lag separately for each train | Predict from elsewhere in the minute |
|---|---|---|
| 2410.4214 → 2411.2878 | No matches between the calls. The second has a three-click copy at 2411.6369 already removed by the paper. | All three pulses of each endpoint have counterparts **outside** this pair. The first appears about 349 ms after three earlier pulses. The second precedes the removed copy. |
| 2413.9107 → 2414.2608 | Two of three match at about 350 ms. | Two match to 1.5 ms and neither to 0.75 ms. |
| 2428.0574 → 2428.7562 | All three later pulses line up with pulses 3, 4 and 6 of seven at 355.82 ms. No shifted search among 64 ties. Tightening to 0.75 ms leaves two. | Zero pass. Observed arrivals are 3.79, 1.70 and 1.90 ms later than predicted. |
| Already removed pair at 2411.2878 → 2411.6369 | Three of three match. | Three of three match, two at 0.75 ms. |

[NJ-01](july-joins-plan.md) searched for extra pulses with sensor delay changing by 1–3.5 ms and limited the spread among partners to 0.6 ms. The first call's three earlier counterparts span 0.829 ms, so the initial search kept only two. Removing the species frequency veto did not increase the counts. **Waveform shape failed as a specific check.** On the last pair the later pulses' median correlation was 0.332, against 0.346 and 0.337 after cyclic reassignment. The control also failed this check. See [pulse output](july-joins-output.txt).

[NJ-02](july-background-plan.md) masked all three intervals on both sides of the fit, including the control. It used the same range of changes in delay but allowed directions to vary across a train. The best line gave 350.80 ms at second 20 of this file, increasing by 0.27 ms per second. It joined 21 other pulse pairs over 33.25 s in five 5 s bins, against at most six in 12 displaced searches. It predicted **8 of 12** distinct later-path pulses, including the three in the excluded control. Shifting those predictions 40 ways gave at most one match. The first two groups precede the earliest training match at second 19.86, so predictions there extrapolate. Dropping each occupied fit bin gave delays of 353.13–353.75 ms at second 29. See [predictions and residuals](july-background-output.txt).

These are dependent pulses in one selected minute. The controls describe specificity in this recording. A curved or changing path, missed pulses and independent sources remain possible. The direction separation alone cannot establish who clicked or whether a whale responded.

## How much can this change the headline?

The paper's half-count rate ratio and 95% log jackknife intervals over 300 s blocks reproduce. The last two rows are stress tests chosen after seeing the paper.

| Treatment | Joins | Waits | Join rate / wait rate |
|---|---:|---:|---:|
| Published | 20 | 40 | 1.19 (0.63–2.25) |
| Remove the three joins only | 17 | 40 | 1.02 (0.54–1.92) |
| Remove every pair touching any of the six endpoints | 17 | 39 | 1.04 (0.55–1.98) |

## Replay

From this branch's experiments directory, with its original array_codas.py. Tested with Python 3.12.14, NumPy 2.3.5, SciPy 1.16.3 and soundfile 0.13.1. Download the [published table](https://github.com/ponikarovskii/whales2human/blob/417aef9b8664064d480fc79e1c6d3a0aa0f16d2b/experiments/near-join-calls.csv) and one [NOAA PIFSC HICEAS 2017](https://doi.org/10.25921/e12p-gj65) minute, S08, matching entry 40 (zero based) for 31 July in beat-clicks.md5. All three inputs are digest checked. No audio is redistributed.

```sh
curl -fLO https://raw.githubusercontent.com/ponikarovskii/whales2human/417aef9b8664064d480fc79e1c6d3a0aa0f16d2b/experiments/near-join-calls.csv
curl -fLO https://storage.googleapis.com/noaa-pifsc-bioacoustic/1706_FLAC/1706_20170731_234810_693.flac
python -I july_joins.py near-join-calls.csv 1706_20170731_234810_693.flac
python -I july_background.py near-join-calls.csv 1706_20170731_234810_693.flac
```

The detector uses the July wiring in beat_clicks.py, 50 kHz resampling and zero padding at the file edges. Only the interior 59 s enter. The branches of the two tests were [frozen here](https://github.com/abarsegov/whales2human/blob/af30a7fbe8b531b29efaeebaed70a7e5fe410489/experiments/july-joins-plan.md) and [here](https://github.com/abarsegov/whales2human/blob/d0586fd4fa5eefd677b15bd4925b86f5bb328575/experiments/july-background-plan.md). These are follow-ups prompted by the published rows.
