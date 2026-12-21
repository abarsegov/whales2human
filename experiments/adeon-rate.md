# A neighbor's change in foraging pace did not improve forecasts of the next ten seconds of clicks

On the [26 ADEON recordings from #1060](https://github.com/DenisSergeevitch/whales2human/pull/1060), the second track's own history and context forecast its detected activity better on average than the same model told whether the first track had just accelerated or paused. Adding that distinction **increased date-held-out mean squared error by 6.2%**, from 0.30269 to 0.32150 on log counts. This exploratory rule failed. The result does not exclude weaker coupling or other response times.

The [rate plan](adeon-rate-plan.md) and [scoring code](https://github.com/abarsegov/whales2human/tree/6f9bb01a63beebef6b1849ce8f79ec46769347b6/experiments) were published before forecast scoring, while the acoustic replay was underway. The earlier 3D study tested movement. Here the forecast target was the number of detected clicks from another inferred track. None of #1060's remaining unexamined dates were used.

## Evidence

All 26 pairs of acoustic counts matched the source report. There were 141,442 coherent detections, 141,111 accepted by the geometry check, and four of four deployments passing calibration. Of 26 dates, 16 had at least one eligible event and 12 had both cue types. Nine dates were at BLE and seven at SAV. The resulting 251 events cleared all coverage criteria. Ten files contributed no events under this selection.

- The full-sample acceleration coefficient was positive (+0.13705) and 9 of 16 held-out dates improved. The losses on other dates outweighed these gains.
- By cue type, there were 178 accelerations (one zero outcome) and 73 pauses (no zeros). Date-averaged gains within type were −0.00493 and −0.02318. Some dates have only one type, so these two statistics do not pool by simple weighting.
- With 999 within-date circular shifts of the cue labels the median gain was −0.00506 (central 95% −0.01396 to +0.00235). The planned upper-tail comparison gave p = 0.999. This is evidence against a forecast improvement under that diagnostic. The control does not establish exchangeability or an opposite biological response.

| Comparison | Events | Dates | Gain | BLE gain | SAV gain |
|---|---:|---:|---:|---:|---:|
| Primary | 251 | 16 | −0.01881 | +0.00863 | −0.05409 |
| Count all physical clicks within 6.5° of B's last direction | 251 | 16 | −0.03326 | −0.00689 | −0.06716 |
| At least 25° apart | 200 | 15 | −0.02068 | +0.00625 | −0.06106 |
| Exclude 1 May 2019 | 250 | 15 | −0.02268 | +0.00875 | −0.06983 |

The cone uses the mean direction of B's last five pre-event clicks and no subsequent track assignment for counting. Training only at the other site also lost on each destination, gain −0.00169 at BLE (194 events) and −0.02757 at SAV (57 events).

## Which dates mattered?

Removing one date and refitting every fold gave gains from −0.02980 (without 14 April 2020) to +0.00574 (without 3 May 2020). **Only the latter deletion changed the sign.** These ranges describe sensitivity to individual dates. They are not confidence intervals.

| UTC date | Site | Events | Accelerations | Zeros | Baseline MSE | Extended MSE | Gain |
|---|---|---:|---:|---:|---:|---:|---:|
| 2018-11-29 | BLE | 5 | 2 | 0 | 1.20913 | 1.17801 | +0.03112 |
| 2018-12-18 | BLE | 44 | 40 | 0 | 0.16101 | 0.14916 | +0.01185 |
| 2019-04-17 | SAV | 23 | 15 | 0 | 0.06645 | 0.09295 | -0.02650 |
| 2019-04-30 | SAV | 2 | 0 | 0 | 0.27263 | 0.29088 | -0.01826 |
| 2019-05-01 | SAV | 1 | 0 | 0 | 0.00705 | 0.00103 | +0.00602 |
| 2019-08-26 | BLE | 41 | 38 | 0 | 0.24712 | 0.24334 | +0.00378 |
| 2019-10-15 | BLE | 2 | 2 | 0 | 0.08031 | 0.06153 | +0.01878 |
| 2019-10-30 | BLE | 33 | 21 | 1 | 0.33707 | 0.33921 | -0.00213 |
| 2019-11-05 | BLE | 14 | 10 | 0 | 0.03025 | 0.02172 | +0.00853 |
| 2020-04-02 | SAV | 18 | 10 | 0 | 0.33169 | 0.36036 | -0.02867 |
| 2020-04-12 | SAV | 1 | 0 | 0 | 1.02483 | 1.16308 | -0.13825 |
| 2020-04-14 | BLE | 13 | 7 | 0 | 0.08974 | 0.10694 | -0.01719 |
| 2020-05-03 | SAV | 8 | 3 | 0 | 0.28031 | 0.48375 | -0.20344 |
| 2020-06-08 | BLE | 21 | 10 | 0 | 0.49991 | 0.48224 | +0.01767 |
| 2020-06-15 | BLE | 21 | 17 | 0 | 0.09727 | 0.09199 | +0.00527 |
| 2020-09-28 | SAV | 4 | 3 | 0 | 0.10831 | 0.07789 | +0.03042 |

### Why 3 May mattered

In a [post hoc decomposition](adeon-influence-plan.md) I removed 3 May only from evaluation, keeping the original predictions for the other dates. Mean gain remained negative at −0.00650. The date's direct contribution to the change was +0.01231. Removing it from training too contributed another +0.01224 and took the mean above zero.

The eight cases on 3 May came from seven distinct cues and four inferred tracks. At 426.262 seconds, after a pause on track 0, the count on track 2 was three. That case alone contributed −1.3853 to the sum of eight gains (−1.6275). Removing all cases on that date using a particular track in either role and refitting gave gains of −0.02629 to −0.00076 across the four deletions. Removing one cue and refitting gave −0.02470 to −0.00040. No single deletion of either kind reversed the sign. These checks keep other selected events fixed.

Giving each of the 165 A transitions equal weight within date gave −0.01954. Weighting all 251 cases equally gave −0.00647. Restricting evaluation to dates with at least five cases (241 cases, 11 dates) gave −0.01815, or −0.00175 after refitting. At ten cases (228 cases, nine dates) those values were −0.00304 and +0.00024. The latter also falls below the original coverage requirement of ten dates.

## What could this rule detect?

I froze a [sensitivity plan](adeon-rate-power-plan.md) before forecast scoring, after most files had been processed. I circularly shifted labels within date 200 times. For each assignment I increased the observed target log(1 + N) by log(1 + f) only at synthetic accelerations. This multiplies **one plus the count** by 1 + f, even at zero. It tests sensitivity on the existing observations, with the same dates and predictor values. It does not simulate reception, altered track assignments or new whales.

| Imposed change | Improved average error | Passed all criteria | Pass rate (95% Wilson interval) |
|---|---:|---:|---:|
| 0% | 21/200 | 3/200 | 1.5% (0.5–4.3%) |
| 10% | 69/200 | 20/200 | 10% (6.6–14.9%) |
| 25% | 145/200 | 62/200 | 31% (25.0–37.7%) |
| 50% | 200/200 | 116/200 | 58% (51.1–64.6%) |
| 100% | 200/200 | 193/200 | 96.5% (93.0–98.3%) |

The full rule also requires a positive coefficient, gain at each site and on a majority of dates, gain after every date deletion and an upper-tail shift fraction ≤0.05. Only doubling reached 80% sensitivity among the tested changes. The intervals quantify simulation uncertainty conditional on these data. I checked the fast solver against direct refits, including all 999 shifts of the first zero-change assignment (both p = 0.863) and a held-out fold at each strength.

## What the model could see

I reused #1060's events at the time the detector can declare a change. For acceleration, six regular intervals are followed by three shorter intervals. For a pause, a run of at least six clicks in ten seconds is followed by eight seconds without a click. These are foraging transitions measured at the array. They are different from the ends of social codas studied in #465.

The second track B must show at least ten clicks spanning 19.5 seconds in the previous 30 seconds, a click in the last 2.5 seconds, and at least 15° separation from A. Only the first eligible transition for each B in a rolling 30-second period counts. I did not require B to keep clicking after the cue. A gap can mean true silence, weak reception or tracking loss.

At the decision time I forecast log(1 + B clicks) from 3 to 13 seconds later, excluding the left endpoint. Baseline inputs are B's counts in three preceding 10-second intervals, time since the last B click, its recent median interval, angular separation, time within file and site. The extended forecast adds the acceleration-versus-pause indicator. Both use training-fold standardization and ridge penalty 0.01. Each training date has equal total weight.

I held out each date, compared mean squared error with equal weight per date and repeated the evaluation leaving entire dates out of the cohort. A positive gain means lower test error for the extended forecast. The comparison is conditional on having detected one of the two transitions. It does not compare either transition with ordinary clicking.

I checked each interval count against direct inequalities and all primary predictions against a separate augmented least-squares solver. Predictors use clicks available at the decision time within reconstructed tracks. Whole-file track assignment, species filtering and pooled geometry calibration can use information from later in a recording. This limits the interpretation to a retrospective test.

## Reproduce

Use the [#1060 scripts and manifest](https://github.com/rskvazh/whales2human/tree/3679f2b8f154f21a6094866be132743767fb2f1a/experiments) at the linked commit. P1060 contains adeon_listener.py and adeon-listener.sha256. Preserve the published bytes. DATA is a directory outside the repository. The fetcher verifies existing files and downloads only missing ones. To start a fresh extraction, choose an unused output filename for the local track cache.

```sh
export OPENBLAS_NUM_THREADS=1
python -I experiments/adeon_fetch.py P1060 DATA
python -I experiments/adeon_tracks.py P1060 DATA tracks.npz
python -I experiments/adeon_rate.py P1060 tracks.npz
python -I experiments/adeon_rate_power.py P1060 tracks.npz
python -I experiments/adeon_rate_influence.py P1060 tracks.npz
```

Python 3.12 with numpy 2.3.5, scipy 1.16.3 and soundfile 0.13.1. [Input verification](adeon_fetch.py), [track reconstruction](adeon_tracks.py) and [date-held-out scoring](adeon_rate.py). The script calls the same detector, calibration, geometry inversion, tracking, multipath and species functions as #1060 at 3679f2b8. It checks each of the 26 published file counts. The cache stores accepted times and directions, inferred track membership and the source reference. It stays local.

University of New Hampshire and JASCO Applied Sciences. 2020. [ADEON Raw Passive Acoustic Data](https://doi.org/10.25921/0ysj-0c90). NOAA National Centers for Environmental Information. Accessed 21 December 2026 via the public NOAA Google Cloud mirror. Credit the ADEON team, BOEM, ONR and NOAA NCEI. See the [archive record and terms](https://www.ncei.noaa.gov/access/metadata/landing-page/bin/iso?id=gov.noaa.ncei.pad%3AADEON_Raw_Data). The 26 nine-minute, four-channel recordings from BLE and SAV were selected in [#1060](https://github.com/DenisSergeevitch/whales2human/pull/1060). I reused that exact list, totalling 734,860,287 bytes. No raw recordings or reconstructed tracks included.
