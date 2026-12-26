# Does the ordering of rapid clicks help forecast the other tag's next minute?

**The error fell by nine centimetres against a baseline error of 28.51 m. The gain failed the 1% requirement and vanished without one date.** The test also missed its planted positive control. We have no reliable evidence that this statistic improves the movement forecast. The failed control limits how strongly we can interpret a negative result.

26 December 2026 UTC · @abarsegov with OpenAI Codex. Codex designed the test, wrote and ran it. A separate worker implemented a least-squares check and an independent timing formula. [Frozen plan](https://github.com/abarsegov/whales2human/blob/0185667dfed9c23bd3594beddaf73ed502d43275/experiments/buzz-order-motion-plan.md) · [All primary scores](buzz-order-motion.txt) · [Forecast](buzz_order_motion.py) · [Independent checker](buzz_run_check.py)

## A small gain that did not travel well

There were 1,249 forecasts on the seven near dates. Of these, 1,191 had a usable endpoint and represented 1,144 rapid series on sender tags. One series can yield more than one forecast when three tags are present. Average errors below give equal weight to dates. A positive gain means that adding timing lowered mean absolute error.

| Date | Scored | Without order, m | With order, m | Gain, m |
| --- | ---: | ---: | ---: | ---: |
| 10 Sep 2003 | 245 | 22.666 | 22.896 | −0.230 |
| 18 Jul 2005 | 28 | 19.699 | 19.649 | +0.050 |
| 20 May 2018 | 183 | 29.306 | 29.291 | +0.015 |
| 29 Aug 2019 | 334 | 33.495 | 33.429 | +0.067 |
| 12 Sep 2019 | 209 | 35.273 | 35.097 | +0.176 |
| 16 Sep 2019 | 175 | 33.452 | 33.394 | +0.058 |
| 3 Aug 2021 | 17 | 25.672 | 25.169 | +0.503 |
| **Seven dates** | **1,191** | **28.509** | **28.418** | **+0.091** |

The history model alone gave 28.520 m. Timing beat the baseline on six dates, with an overall reduction of **0.320%**. It beat 191 of 199 within-run permutations (upper fraction 0.045). The magnitude and deletion requirements both failed. Removing the small Azores date and retraining every fold gave −0.00014 m. The far comparison improved by 0.144 m on 66 cases. Such a gain need not require sound exchange.

Moving A's clock −20 s and +20 s gave −0.044 and +0.132 m after rebuilding eligibility. Keeping only the first forecast per recipient and then waiting over a minute to issue another gave +0.186 m on 796 forecasts. Excluding Norway gave −0.040 m across the remaining three dates. These are sensitivity checks on overlapping data.

## Why the positive control missed

Before fitting, we specified an artificial addition to the movement outcome. It is proportional to the timing feature and saturates at ±10 m. The mean absolute addition was 6.75 m. Even so, timing reduced error by only **0.182%** on those modified records and beat 178 of 199 permutations. That is a failed sensitivity check.

We then [fixed a post hoc diagnostic](https://github.com/abarsegov/whales2human/blob/28b9265dc84d2bc1cf60ec6c1d44adf162c12833/experiments/buzz-order-check-plan.md) before reversing the sign of the same addition. [Calculation](buzz_motion_sign.py) · [Output](buzz-order-check.txt)

| Outcome fitted | Error reduction from timing | Shuffled runs beaten |
| --- | ---: | ---: |
| Recorded movement | 0.320% | 191 of 199 |
| Recorded movement plus the artificial term | 0.182% | 178 of 199 |
| Recorded movement minus the same term | 2.458% | 199 of 199 |

**The two signs can interfere differently with the recorded movements.** Both regressions are linear in the outcome when features, training weights and penalty stay fixed. For squared error, the reduction on the sum equals the reduction on the original data plus that on the injected signal alone plus an interaction. In m² that is 0.397 + 17.256 − 14.871 = 2.782. Subtracting the injection flips the interaction, giving 32.523 m². The interaction was negative on six dates and positive on 10 September 2003. All three algebraic checks passed within 1e−6.

The squared-error calculation helps explain the sign asymmetry. Our original metric remains absolute error, where the same decomposition does not apply. The mirror is a diagnostic on modified outcomes. It supplies no extra evidence of a field effect. It also shows why injecting a signal with just one sign into real data can give a misleading impression of sensitivity.

A separate check reversed all runs during training and scoring. This negates the feature, so the fitted coefficient can flip too. Predictions agreed within 1e−6 m. A global reversal would therefore be an ineffective control for this model.

## What could be known when the prediction was issued?

A rapid run has at least ten consecutive gaps under 100 ms. Merge qualifying runs no more than one second apart and take the last run. Ignore a final run containing coincident starts. Five seconds after its last click we can already tell that no further qualifying run began within one second of its end. The first ten qualifying gaps would have taken under a second. A separate scan in timestamp order checks this decision against the batch calculation.

A and B are different tag records. For A use the end of its rapid series. For B use the decision time five seconds later. Require a recorded depth at least 200 m for each and a separation of at least 30 m. At each depth query take the most recent listed measurement at or before that instant, at most 10 s old. Require both histories and the documented Norwegian baseline windows. Issue the prediction **before** requiring later coverage. Measure B's net vertical travel in the next 60 s, positive in the direction of A's initial depth. The model scores absolute error in metres.

The first model uses both depths, the initial separation and its sign, both tags' 20 s and 60 s changes projected toward A's side, and the log counts of recent clicks. The second adds the log count of rapid gaps, log span and coefficient of variation of those intervals. The third adds one number. Set the first and last click times to zero and one and subtract one half from the mean scaled time of the interior clicks. A positive number indicates more clicks late in the run. Reversing the gaps negates this statistic. All 1,191 scored histories passed the separate timing identity check.

Hold out a whole date at a time, with both directions and every use of a shared series together. Give dates equal weight, then cases within each date equal weight. Train each standardized ridge regression on the other dates only, with a fixed penalty of 0.1. A second implementation using augmented least squares checks the predictions. Refit after each whole-date deletion. Assess the far pair separately using all near dates for training.

Randomly permute the intervals within each final run, preserving their values, the run span and its endpoints. A shared sender event gets one ordering across recipients. Refit the candidate 199 times with training-only standardization. The other two models have identical inputs across permutations. The upper fraction adds one to the number of shuffled gains at least as large as observed and divides by 200. This measures sensitivity to order. Ecological timing need not be exchangeable, and all dates have already been examined.

## Scope and replay

The [source credits, versions, terms and three local inputs](buzz-depth-focus.md#inputs-and-replay) are the same as for BL. These are S429C (Tiago A. Marques and the original field teams including DSWP), S148M (Saana Isojunno, 2005 and 3S teams) and S160W (Wensveen et al., 3S-2019-OPS). Reuse follows [#2061](https://github.com/DenisSergeevitch/whales2human/pull/2061). All input hashes are checked. The reader uses retrospective annotations and clock alignment, including the Norwegian minute tables. The seven near dates lost 58 issued forecasts to unavailable endpoints or baseline coverage. The previous [target-depth check](buzz-depth-focus.md) used different selection and interpolation. Its case totals do not define this forecast sample.

The design cannot verify whether the tag wearer made the clicks, separate all echoes or copies, establish that B heard A, or exclude shared prey and dive state. Animal identities may repeat across dates. The 2005 clock alignment has a known depth discrepancy. No independence claim, direct communication test or fresh biological replication.

Run from this branch with Python 3.12, NumPy 2.3.5, pandas 3.0.1 and rdata 1.1.0. Preserve LF endings for the input code.

```sh
set -eu
: "${D:?Set D to the directory holding the three input files}"
git fetch https://github.com/DenisSergeevitch/whales2human.git refs/pull/3503/head
rev=76f34b18fb0afb8e9908eb152d43238ea92d76e6
P=$(mktemp -d)
mkdir -p "$P/towards-buzz"
for f in towards_buzz.py other_dates.py
do
    git show "$rev:experiments/towards-buzz/$f" > "$P/towards-buzz/$f"
done
OPENBLAS_NUM_THREADS=1 python -IB experiments/buzz_motion_sign.py all "$P" "$D" > "$P/result.txt"
cat experiments/buzz-order-motion.txt experiments/buzz-order-check.txt > "$P/expected.txt"
diff -u "$P/expected.txt" "$P/result.txt"
```
