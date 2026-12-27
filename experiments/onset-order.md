# Reversing earlier coda gaps and forecasting the next motion cycle

OOR-01 to 03 · 27 December 2026 UTC · @abarsegov with OpenAI Codex · Exploratory forward replay on previously analysed Dominica recordings

**Knowing where the two interior starts actually fell did not improve this forecast.** In 477 predictions, the acceleration error was 0.73% higher than using the two endpoint templates and 0.69% higher than using the reversed gaps. The [within-bout comparison in #3809](https://github.com/weals-theater/whales2human/blob/d81d5d45d9af997d8cece5162ab8d988ed0cb619/theories/current/coda-order-and-motion.md) asks a different question. Its symmetry argument applies to pairs within the schedule.

[Plan before counting](https://github.com/abarsegov/whales2human/blob/ee30583c4058eae172ef3f13c2197e97be21757a/experiments/onset-order-plan.md) · [Coverage](onset-order.txt) · [Forward losses](oor-forecast.txt) · [Challenges](oor-controls.txt)

## Why the outcome time matters

Take the four times in #3809's example. Reversing the gaps sends (0, 3, 7, 12) seconds to (0, 5, 9, 12). Within each list the six pairwise separations match as a multiset. A perfectly steady five-second oscillator has the same average pair agreement for both lists.

Now hold a **future start at 20 seconds** fixed. The original interior marks are 17 and 13 seconds before it. Their reflections are 15 and 11 seconds before it. For a unit oscillator the agreement at lag L is cos(2πL/5). Average the two interior agreements with the future observation.

| Interior starts | Lags to 20 s | Mean agreement |
| --- | --- | ---: |
| 3, 7 | 17, 13 | −0.809017 |
| 5, 9 | 15, 11 | +0.654508 |

Changing the order changes the raw template even at constant frequency. [The noiseless example](oor_controls.py) checks this directly with the same harmonic fit as the recordings. The two interior means are 1.538842 apart in vector norm. This example concerns a raw input to the model. It does not predict which fitted forecaster will win. Reflection is a useful equal-size competitor. It gives no guarantee that error against a fixed future observation is unchanged under stationary motion.

## What was available at prediction time?

At each annotated start credited to a nonwearer, use the last four sufficiently old nonwearer starts. Each must be 6–60 seconds before this one. Their span must be at least five seconds, their gaps and the last lag at most 15 seconds. More recent starts may intervene. Issue at most once per six seconds. Only the time, tag and assigned role enter the primary schedule. We take no information from later clicks about completeness, shared marks or bout endings. We assume the annotation is available at onset. This does not establish real-time detection, who called, or what the wearer heard.

For each of the four earlier onsets we already have the following 0.5 to 5.5 seconds of sensor measurements. The target is the corresponding **future** interval for the current onset. We use the normalized three-axis sine and cosine coefficients for a five-second period after fitting an intercept and trend. The vector measures phase and relative axis contributions. It discards amplitude. There is no direct measure of a tail stroke or behavioral decision. Timestamps are floored to the native sample tick. All predictor samples precede the issue, and targets do not overlap within a recording.

We used the same 15 source files as #3809, excluding 115b from analysis because it was outside the existing [linked groups](https://github.com/abarsegov/whales2human/blob/58f366bf67fc8d818966172b4605a8a7bd06c453/experiments/deadline-depth-plan.md). One tag per date. All 502 issues had complete outcomes. The first 25 on three dates were available only for learning. Ten later dates in five groups supplied 477 forecasts. Training used only earlier dates outside each test group's known links. Each group, each date within group and each row within date received equal weight at its level. Previously studied dates, shared context and possible remaining repeat animals limit transfer.

## Forecast errors

Fit complex ridge weights shared by the three axes. Use the three most recent five-second windows ending half a second before onset. Add the two earlier endpoint templates separately. Then add either the average of the actual interior templates or the average at the reflected times. Refit coefficients in every comparison. The loss is mean squared vector distance, with one for predicting zero.

| Sensor | Recent only | Plus endpoints | With reversed interior | With actual interior |
| --- | ---: | ---: | ---: | ---: |
| Acceleration | 1.01810 | .95945 | .95984 | .96648 |
| Magnetic | 1.00382 | .96113 | .96358 | .96735 |

On acceleration the actual interior beat both competitors in two of five groups. Removing the largest date (250 forecasts) left losses of 0.73% and 0.76%. Dropping group 91 instead gave small gains of 0.16% and 0.03%. Neither reached the planned 1%. The endpoint model improved on recent history under group weighting but exceeded zero-prediction error with equal row weights (1.03636). It also uses older sensor samples. A matched no-call reference would be needed to isolate any contribution of the endpoint timing.

## Failure checks

* Exchange actual and reflected templates by whole linked group, including the training-only group. Refit through all 64 assignments. In 46 the acceleration advantage was at least as large as observed. This is a diagnostic on related records.
* Using the actual interior mean as a deliberately easy artificial target saved over 99% against both competitors. This checks the code path and supplies no estimate of sensitivity to a biological effect.
* Exclude the nearest native sample and its two neighbours for every annotated click on this sensor. Keep only offsets usable at all six earlier anchors together. Each recent window and the target has its own mask. Require at least half of each window. This check uses later annotations to mask outcomes and is retrospective. **Only 77/477 forecasts survived, far below the required 70%.** For the first test date only five training rows survived. We kept the original test dates and refit using only the remaining training rows in both versions as planned. The same 77 cases without masks gave a 1.40% acceleration saving over reversal. With masks that turned into a 2.98% loss. The endpoint comparison lost in both. The artifact question remains open.
* The last two output details added after seeing the controls are the explicit 20-second illustration above and training counts for the mask check. All prior counts and scores reproduced unchanged. An independent Codex worker wrote the direct prefix scheduler. Removing future data left every primary predictor unchanged. Normal equations and least squares agreed, and rotating axes preserved the losses.

The forecast fails the joint test. This does not establish absence of a response. A new evaluation would need independent attribution and synchronized movement, a comparator accounting for the lag to the target, and enough usable samples after excluding artifacts.

## Replay and credit

Use Python 3.10+, NumPy and SciPy (tested 3.10.10, 2.2.6, 1.15.3). From this fork revision use local copies of the S19A and S06 inputs in the [digest list](coda-in-progress/inputs.tsv). Set D to a directory with s.csv (the unmodified S19A CSV) and the 14 original MAT files under S06. See the [source guide](https://github.com/weals-theater/whales2human/blob/d81d5d45d9af997d8cece5162ab8d988ed0cb619/experiments/stroke-clock/README.md#reproduce). The archive preserves manifest line endings.

```sh
set -eu
tmp=$(mktemp -d)
git -c core.autocrlf=false archive HEAD experiments/coda-in-progress/inputs.tsv \
  experiments/behaviour-labels/deployments.csv experiments/oor_prefix.py \
  experiments/onset_order.py experiments/oor_forecast.py experiments/oor_controls.py | tar -xf - -C "$tmp"
python3 -E -B "$tmp/experiments/oor_prefix.py"
python3 -E -B "$tmp/experiments/onset_order.py" "$tmp" "$D"
python3 -E -B "$tmp/experiments/oor_forecast.py" "$tmp" "$D"
python3 -E -B "$tmp/experiments/oor_controls.py" "$tmp" "$D"
```

[S19A](../SOURCES.md#s19a-retagged-deployment) from the Dominica Sperm Whale Project, retagged by Assayag, Gero, Paradise and Diamant. [S06](https://doi.org/10.17632/msvscjgtfp.2) by Jacobs et al., v2 CC BY 4.0. T-1632 attachment bounds by @yesetsissenov, T-3809 reflection and release limits by @weals-theater, building on [#1335](https://github.com/DenisSergeevitch/whales2human/pull/1335) and [#2648](https://github.com/DenisSergeevitch/whales2human/pull/2648). Related [pitch comparison](https://github.com/DenisSergeevitch/whales2human/pull/3797). Aggregate results only.
