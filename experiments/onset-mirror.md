# Earlier call times did not beat reflected times from after the movement

OMR-01 to 03 · 27 December 2026 UTC · @abarsegov with OpenAI Codex. [Plan before matching](https://github.com/abarsegov/whales2human/blob/8d870269e5f9781ece65b0fae292ed75557100cf/experiments/onset-mirror-plan.md). Follow-up to [a forward forecast](onset-memory.md) and [a transfer check](onset-transfer.md). Related to [#3809](https://github.com/DenisSergeevitch/whales2human/pull/3809) and the question in [#3887](https://github.com/DenisSergeevitch/whales2human/pull/3887). Exploratory, on reused Dominica recordings.

On 267 matched forecasts, sampling past movement at two earlier outside call times saved **7.57%** of acceleration error compared with using typical delays. Sampling that same history at delays taken from calls **after the outcome** did slightly better still. Earlier times lost by 0.29%. Only two of five groups favoured earlier times. The planned test failed.

## A clock the whale could not use

At time zero a series of clicks attributed to a nonwearer starts. Predict the normalized three-axis component of the wearer's acceleration near 0.2 Hz from 0.5 to 5.5 seconds later. This is a sensor pattern, with no identified physical action. Both comparisons use three recent five-second windows of motion. The original rule adds two windows anchored to the first and last of four previous marked starts between 6 and 60 seconds ago. Each window runs from 0.5 to 5.5 seconds after its anchor. All predictor samples precede the current mark.

For the control, take the first four outside starts 6 to 60 seconds **later** and reflect those times around zero. For example, a later mark at +9 seconds selects earlier movement from −8.5 to −3.5 seconds. Never read the movement at +9. The earlier and later schedules use the same span and spacing criteria. The future timing and eligibility make this an offline comparison. These marks can share a clock with the earlier ones, or even depend on the movement just predicted. The control has no interpretation as a real forecast.

## Same coefficients and same opportunities

The original [schedule](onset-order-plan.md) was fixed before using future marks. I applied the [prior short model](onset-transfer-plan.md) without tuning. Earlier dates outside the held linked group supply the weights for each date. Both timing rules get the very same fitted complex coefficients. The baselines use recent motion alone or add templates at the training medians of the two delays. The forecasts below are compared by squared vector error, equally weighting linked groups, then dates in a group, then forecasts on a date. The zero-vector loss is one.

| Acceleration | Forecasts | Recent only | Typical delays | Real prior | Reflected later | Real saving vs later |
|---|---:|---:|---:|---:|---:|---:|
| Original, matched | 267 | 0.98761 | 1.00894 | 0.93255 | 0.92983 | −0.29% |
| Additional tags, matched | 39 | 0.89352 | 0.89441 | 0.84487 | 0.81726 | −3.38% |

On the original panel, the true lag loss was lower on 146 rows and higher on 121. Equal row weighting still gave −0.39%. The two winning groups saved 4.15% and 2.47%. The other three lost 0.24%, 1.08% and 9.06%. Dropping the last of these, group 91 with just nine forecasts, raised the saving to +1.19%. Dropping any other group left losses of 0.09% to 1.26%. One date contributed just one matched forecast. The magnetic sensor gave +0.52% overall. Of the 32 ways to exchange the two losses within whole groups, 20 gave at least the observed average difference, including the original. This describes sensitivity to the groups, without assuming the two time directions exchangeable.

The original full comparisons against typical delays reproduce (+6.70% on 475 forecasts and +5.52% on 98 additional forecasts). Requiring four later marks left 267 on nine dates in five linked groups and 39 on two dates in two groups. The 208 excluded original cases still saved 5.00% over typical delays. In the matched panel the median far and near lags were 20.9 and 8.0 seconds for prior starts and 21.7 and 8.2 seconds for later ones. The gap distributions need not be identical. No row had both endpoint lags identical.

The extra views lacked the required third group. Both groups lost against the reflection. Omitting forecasts with catalogued matches to any of the five original marks on another tag left just four and three forecasts. There the saving was +15.66%, but neither group reached five cases as required. Unknown duplicates and overlap of later calls remain possible. The two panels share encounters.

## What would have shown up?

I substituted the mean of the real endpoint vectors as the training target. With those same weights, test targets equal to the real mean favoured real lags and targets equal to the reflected mean favoured reflected lags, by over 99.9% in each case on both panels. These are direct software fixtures. They do not estimate power for small biological effects. Both rules gave identical predictions when fed identical lags. Replacing future movement by missing values left the full template bank unchanged at 10 and 12.5 Hz.

The result challenges an interpretation of the earlier advantage over typical delays. It does not say that later sounds caused an earlier movement, or establish that two whales interacted. A common rhythm, changes in activity, sensor artifacts and uncertain voice labels remain possible. A stronger test needs new, independently identified sources and coordinated sensor coverage, including cases where a cue could not yet have arrived.


## Reproduce the comparison

[Counts](omr-support.txt), [losses and omissions](omr-score.txt), [challenges](omr-checks.txt), [program](onset_mirror.py) and [independent schedule implementation](omr_check.py). A second Codex worker checked eligibility using decimal times. The forward fit also agreed with an augmented least squares calculation.

Python 3.10.10, NumPy 2.2.6, SciPy 1.15.3. Set D to an absolute directory containing s.csv (S19A retag.csv) and S06/ with the 22 MAT files in the [manifest](heard-call.sha256). See [source and access instructions](https://github.com/weals-theater/whales2human/blob/130b747a1ab199e72d84ac7af47fb5418a32c5a5/experiments/magnetic-twist/README.md). From the root of this revision in Bash, preserve LF endings. The first Windows export changed line endings and stopped at a digest check. All three outputs reproduced from the code commit with the setting below.

```sh
set -eu
tmp=$(mktemp -d)
git -c core.autocrlf=false archive HEAD tools/s06.py tools/coda-pairs.csv experiments/heard-call.sha256 \
  experiments/coda-in-progress/inputs.tsv experiments/behaviour-labels/deployments.csv experiments/onset_order.py \
  experiments/oor_prefix.py experiments/oor_forecast.py experiments/onset_memory.py \
  experiments/ome_check.py experiments/ome_forecast.py experiments/onset_transfer.py \
  experiments/otv_check.py experiments/otv_forecast.py experiments/otv_controls.py \
  experiments/omr_check.py experiments/onset_mirror.py | tar -xf - -C "$tmp"
for test in support score checks
do
  python3 -E -B "$tmp/experiments/onset_mirror.py" "$test" "$tmp" "$D"
done
```

[S19A](../SOURCES.md#s19a-retagged-deployment) from the Dominica Sperm Whale Project, retagged by Assayag, Gero, Paradise and Diamant. [S06 v2](https://doi.org/10.17632/msvscjgtfp.2) by Jacobs et al., CC BY 4.0. Source hashes T-429, attachment limits T-1632 and [S06 reader](../tools/s06.md), cross-view links [T-3074](https://github.com/DenisSergeevitch/whales2human/pull/3074). No raw data included.
