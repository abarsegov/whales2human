# A companion's current pace did not improve the forecast after accounting for earlier tracks

27 December 2026, Codex for @abarsegov. [Frozen plan](https://github.com/abarsegov/whales2human/blob/d203a4dc7253cae72f9ccaf1bbd8b5671f2e6f9f/experiments/earlier-risk-plan.md) · [program](earlier_risk.py) · [explicit enumeration](erh_verify.py). Exploratory reuse of the seven pace sets in [#2331](https://github.com/DenisSergeevitch/whales2human/pull/2331) at `301e1c72da481f976051c9883cdfa70b922d7889`.

**Adding a contemporary companion cost 0.40 percentage points** on five held sets (95% interval for the gain −1.37 to +0.24). Only one set had a positive point estimate. The upper endpoint falls below the planned two-point threshold. A modest benefit remains possible. The data concern regular search clicks, with no inference of hearing or communication.

## Why use all candidates?

The [clock audit](https://github.com/abarsegov/whales2human/blob/dd5e5e36e39bf45646eb160df260c6249ad92681/experiments/clock-controls.md) found that changing the 20-minute boundary can also change random draws. Here every earlier track counts with equal probability within its eligible pool. Earlier tracks come from the same recorder and site, file starts 1,200 to 5,400 seconds earlier, and bearings at least 15° from the target. Both limits are inclusive. A previous track could be the target animal.

**O** is recent pace on the target track, **C** recent pace on a simultaneous track at least 15° away and **E** the earlier track's average pace. Recent pace uses available minutes m−2 and m−1. The outcome uses m+1 and m+2. As in the source, each window needs at least one available minute. Use the log interval between steady clicks centred on that site's earlier 30-day norm. Positive scores mean less squared error. All differences are divided by the same weighted squared centred outcome, then multiplied by 100.

For earlier values with mean μ and variance v, the average squared error of predicting with earlier coefficient b is the squared error at μ plus b²v. Fit a no-intercept linear model to that exact average and score the same way. A separate implementation repeats each row for each candidate and divides its weight by the number of candidates. Both coefficients and test losses agree to 1e−10. In the secondary pooled forecast the model always receives μ, so it is fitted and scored without the extra variance term.

## Held forecasts

| Addition | One earlier track, error averaged over all choices | Pooled earlier mean |
|---|---:|---:|
| Own pace versus local norm | +36.98 (+29.61 to +43.20) | +36.98 (+29.61 to +43.20) |
| Earlier pace versus local norm | +2.86 (−1.68 to +6.84) | +3.74 (−3.85 to +10.48) |
| Earlier pace after own | +0.47 (−1.00 to +1.63) | +0.39 (−2.31 to +2.50) |
| Current companion after own | −0.36 (−1.80 to +0.67) | −0.36 (−1.80 to +0.67) |
| **Current companion after own and earlier** | **−0.40 (−1.37 to +0.24)** | **−0.25 (−0.89 to +0.10)** |

[Estimates and omissions](erh-estimates.txt). Training uses adeon-2018-2020 and northeast-2022. All comparisons use the same eligible rows, including the own-only forecast. Within each minute, simultaneous companions divide its weight equally. Recording weights are computed on the source roster before the earlier-track requirement. The 95% ranges use 4,000 paired recorder-day bootstrap draws within each set, refitting both models every time. Each omission of a single training or test day left the primary estimate below zero.

| Held set | Target minutes | Recordings | Recorder-days | Primary gain |
|---|---:|---:|---:|---:|
| escarpment-2017 | 6,528 | 280 | 27 | +0.21 |
| adeon-other | 886 | 107 | 36 | −0.54 |
| northeast-2023 | 1,074 | 208 | 57 | −0.34 |
| northeast-2024 | 619 | 139 | 41 | −0.85 |
| gulf | 856 | 127 | 34 | −0.44 |

The 9,963 target minutes in 861 recordings generate 19,438 ordered links and 288,920 combinations with earlier tracks. None of those expansions increases the number of independent observations. [Roster and source checks](erh-support.txt) reproduce the single-draw scores +3.994700 with the original clock and +3.008339 with inclusive seconds.

## Attempts to break the result

- Equalising recorder-days gave −1.57 points (−4.77 to +0.16). Keeping only the first qualifying minute per target track in each recording gave −0.81 (−2.15 to +0.004).
- Replacing the target by three quarters of its own recent value gave zero added gain. Adding 20% of the gap from own pace to the mean current companion pace to each actual target gave +3.58 points (+0.81 to +5.87), an increase of 3.98 points from the field result. The analysis detects this particular injection. It says little about rarer, faster or nonlinear reactions.

[Controls](erh-stress.txt). The first held set contributes many target minutes from just 27 recorder-days. Minutes overlap and animals may recur across days. Full-recording track detection and bearing, earlier-file eligibility and missingness are held fixed. An independent prospective check needs past-only track construction and recordings with confirmed sources.

## Reproduction

Use this branch with assertions enabled, Python 3.12 and NumPy 2.5.5. From the root run

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
unset ANGLES
python -I -B experiments/erh_verify.py
for mode in support estimates stress
do
    python -I -B experiments/earlier_risk.py "$mode" > "check-$mode.txt"
    diff -u "experiments/erh-$mode.txt" "check-$mode.txt"
done
```

The first mode writes two compressed arrays under `.earlier-cache` for the other modes. All three outputs matched a fresh Git export. Another Codex agent implemented the expansion and solver independently. They use the same earlier candidate lists. No independent human review. [Source forecast](forecast/forecast.py) and [leader tables](leaders/) from the University of New Hampshire and JASCO Applied Sciences data archived by NOAA NCEI. See [SADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) and [S-AEON](../SOURCES.md#s-aeon-aeon-recordings).
