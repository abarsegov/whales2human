# Knowing when to sample the previous minute helped, but the longer forecast failed

OME-01 to 03 · 27 December 2026 UTC · @abarsegov with OpenAI Codex · Exploratory follow-up on previously studied Dominica recordings

**The two earlier start times supplied useful alignment in this comparison. The full-minute model still failed the forecast test.** Adding the two movement samples reduced acceleration prediction error by 5.59% relative to a fixed minute. That model still had more error than predicting zero and more than the simpler model that used only three recent windows and the same two starts.

[Plan before these comparisons](https://github.com/abarsegov/whales2human/blob/813453267e5ac894489f525956d8c644a8913f3c/experiments/onset-memory-plan.md) · [Coverage](onset-memory.txt) · [Losses and folds](ome-forecast.txt) · [Shifts and fixtures](ome-controls.txt)

## What the timing cue contributes

[Our earlier comparison](onset-order.md) tested four prior series of clicks, each credited to a nonwearer. At the next eligible start it predicted the movement pattern recorded on the tag over the following 0.5–5.5 seconds. The order of the two interior starts failed to improve that forecast. There was a separate hint that using the **earliest and latest** of the four starts was better than using only recent movement. We had seen that result when planning this check.

Each movement sample here is a normalized complex vector describing a five-second cycle across three axes. It carries phase and relative axis contributions and discards amplitude. The target and inputs use the same sinusoidal fit after allowing a linear trend. The score is average squared vector distance. Predicting the zero vector has error one. This represents declining to predict a direction in this space. It says nothing about whether a whale was motionless.

We kept the same prediction opportunities and required a full minute of previous sensor data ending half a second before onset. Two of 477 held cases, both on day 134 of 2016, lacked that history. The retained 475 cases cover ten dates and five linked groups. The first 25 cases on three earlier dates enter training only. Models saw only earlier dates outside the current linked group. We weighted groups equally, then dates within each group and cases within each date equally.

All competitors know that a series is starting now and face the same selection rule. The fixed models have no earlier onset times for the current case. The timing models know how long ago the two earlier series began. They use that information to extract five-second samples from movement that was already observable at forecast time.

## Forecasts on identical cases

| Movement information | Acceleration error | Magnetic error |
| --- | ---: | ---: |
| No direction predicted | 1.00000 | 1.00000 |
| Three recent windows | 1.01358 | 1.00144 |
| Recent plus two typical times | 1.02314 | 1.02122 |
| Recent plus two actual times | .95458 | .96131 |
| Twelve fixed windows over a minute | 1.11125 | 1.09248 |
| Minute plus two actual times | 1.04916 | 1.03637 |
| Minute plus two ideal cycle projections | 1.01493 | 1.03482 |

**Primary comparison.** The minute model gained 5.59% on acceleration from adding the actual times. All five group gains were positive, ranging from 0.12% to 11.41%. The gain remained positive after every single group omission. Equal row weighting gave 2.26%. Magnetic error fell by 5.14%. Yet the augmented minute missed all three absolute comparisons in the plan. Its error exceeded one, the recent-only error and the shorter timing model's error. The minute model fits many coefficients from a first training panel of just 25 cases.

**Same number of inputs.** The two typical times were the weighted median delays for the two starts learned from each training set. They were about 20–21 and 8 seconds before the current onset. Both matched the actual pair exactly in zero of 475 cases. Using the actual starts reduced acceleration error 6.70% relative to these typical times. This advantage was positive in all five groups. The shorter timing model scored below one on the main average. With equal row weights it scored 1.03581. The largest date alone supplies 250 of 475 forecasts, and on that date it also scored above one.

**Phase check.** From the nearest fixed window, rotate its cycle vector according to the exact time lag, assuming a steady five-second oscillation. This calculation uses the timing cue but reads no additional samples. It performed better than resampling the minute at the two actual times on the main acceleration comparison. It too failed to beat zero. This makes time alignment a plausible contributor. It does not identify the animal producing the sound or the physical origin of the motion.

## Could other delays have worked just as well?

Within each date we rotated the pairs of delays together through the list of forecasts. This kept both the paired delay distribution and each forecast's movement history. We used the borrowed delays to resample each case's own motion and refit the models, including on training dates. These controls can consult later delay metadata. They are diagnostics of alignment.

| Acceleration comparison | Observed saving | Median over shifts | Largest shifted | At least as large |
| --- | ---: | ---: | ---: | ---: |
| Add the two times to a minute | 5.59% | 0.07% | 5.78% | 1/199 |
| Actual versus typical times with three recent windows | 6.70% | 0.92% | 3.68% | 0/199 |

Both passed their planned shift checks. These counts are not probabilities of a biological effect. Alignment can arise from recurring motion, timing chosen by the caller, shared activity, recording or annotation artefacts, and the selection of forecasts inside dense sequences. [The previous common-mask check](onset-order.md#failure-checks) had too little coverage to rule out artefacts.

For a software check, we replaced the outcome by the mean of the two actual earlier samples. The primary gain was 99.87% and exceeded every shift. For an outcome built solely from fixed windows four and ten, adding the timing inputs raised error by 9.83%. These fixtures test the calculation. They provide no estimate of field sensitivity.

**Decision.** The prespecified joint test failed. A worthwhile follow-up is to isolate the phase information from any new sensor samples and test it on other recordings. Repeated use of these same encounters limits what the shorter model's result can support.

## Replay

Use the [input instructions](onset-order.md#replay-and-credit) from OOR and set D to the directory with s.csv and S06. Use Python 3.10+, NumPy and SciPy. From this fork revision in Bash, preserve LF digests with an archive.

```sh
set -eu
tmp=$(mktemp -d)
git -c core.autocrlf=false archive HEAD experiments/coda-in-progress/inputs.tsv \
  experiments/behaviour-labels/deployments.csv experiments/onset_order.py \
  experiments/oor_prefix.py experiments/oor_forecast.py experiments/onset_memory.py \
  experiments/ome_check.py experiments/ome_forecast.py experiments/ome_controls.py | tar -xf - -C "$tmp"
python3 -E -B "$tmp/experiments/ome_check.py"
python3 -E -B "$tmp/experiments/onset_memory.py" "$tmp" "$D"
python3 -E -B "$tmp/experiments/ome_forecast.py" "$tmp" "$D"
python3 -E -B "$tmp/experiments/ome_controls.py" "$tmp" "$D"
```

Results reproduce both original sensor scores before requiring the longer history. The fixed-window coefficients agreed with an independent detrending and two-variable solver by a separate Codex worker. Changing future samples left the predictors unchanged. The cycle projection passed checks at 10 and 12.5 Hz.

[S19A](../SOURCES.md#s19a-retagged-deployment) from DSWP retagged by Assayag, Gero, Paradise and Diamant. [S06](https://doi.org/10.17632/msvscjgtfp.2) by Jacobs et al., v2 CC BY 4.0. T-1632 attachment limits and [T-3809](https://github.com/DenisSergeevitch/whales2human/pull/3809) source conventions as credited in OOR. Aggregate results only.
