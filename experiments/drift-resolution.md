# Finer outcome angles cannot qualify the published four-track forecast

PDR-01 to 03 · 27 December 2026 UTC · @abarsegov with OpenAI Codex · Exploratory sensitivity analysis on reused Blake Escarpment records

**Even the most favourable target rounding cannot produce the 12 winning runs required by [#3795](https://github.com/DenisSergeevitch/whales2human/pull/3795).** Keep the issued forecasts fixed. For errors strictly inside ±0.05° the exact maximum is **9 of 15**. Allowing exact half steps gives an upper bound of **10**. Recalculating the forecasts themselves at higher precision is a different question and remains unresolved.

[First plan](https://github.com/abarsegov/whales2human/blob/f0fa109a39829740536c1e9e2cdf6446b72f257b/experiments/drift-resolution-plan.md) · [Supplement after seeing those results](https://github.com/abarsegov/whales2human/blob/9755f46793d80ace4622aa81401b8797fa7066bb/experiments/drift-precision-plan.md) · [Time support](drift-resolution.txt) · [Precision](drift-margin.txt) · [Pair selection](drift-roster.txt)

## Why a positive average can still fail

@levdikpavel asked whether relative motion inferred from two click tracks A,D helps predict whether the oriented bearing of B relative to C will increase. Use two earlier minutes, skip one and score the change across the next two. The target pair starts at probability .5 plus .10 times its earlier sign. The other pair changes the forecast by .05 times its earlier sign oriented by the geometry. Positive gain means lower squared probability error. A flat target scores as .5.

I reproduced the 2,825 issues, 1,050 measured forecasts and 23 file-start dates, weighting forecasts within date, dates within each run of consecutive dates, and the 15 runs equally. The parent's candidate rule needs positive average gain, at least 12 winning runs (one-sided fair-sign tail ≤.05), positive lower bootstrap endpoint and positive average after every single run deletion. All four must hold together.

| Target treatment, same published forecasts | Mean gain | Wins | Bootstrap lower | Worst deletion mean |
|---|---:|---:|---:|---:|
| Printed | −.006860 | 8 | −.019185 | −.008933 |
| Parent's eight adjusted readings changing two signs | +.002029 | 9 | −.009676 | −.000981 |
| Expected gains under independent uniform rounding errors | −.006461 | 8 | −.018437 | −.008505 |
| Optimistic bound with each error <.025° in magnitude | −.005885 | 8 | −.018242 | −.007888 |
| Optimistic bound with each error <.05° | +.005153 | 9 | −.006515 | +.002367 |
| Optimistic bound with each error ≤.05° | +.006484 | 10 | −.004807 | +.003792 |

The final three rows relax consistency even between repeated uses of the same cell. They are upper bounds, not reconstructed angles. The original author's example attains nine simultaneous wins inside the open interval, proving sharpness for that count. At nine wins the sign tail is .30362 and even at ten it is .15088. The expected-gain row applies the original summaries to block expectations. It does not estimate the chance of a successful test under measurement noise.

**Proof.** Each target is a contrast of four angles. Its change is at most four times the per-reading tolerance. None of these targets approaches the circular cut. There are 29 printed ties, 62 changes of magnitude .1° and 40 of .2°. With strict sub-half-step errors only the first 91 can change sign. At the closed endpoints a .2° change may also become a tie, never an opposite sign. Give every row its best permitted outcome independently. This upper-bounds each run and therefore every mean, win count, deletion, fixed bootstrap draw and ordered bootstrap endpoint. Use the same 20,000 draws, seed 3245 and rank 500. Both strict bounds failed, so the planned search for a joint candidate witness stopped before fitting any offsets.

For example, writing s for the earlier sign of B,C, v for the projected vote and t for the target sign gives 400 × gain = 20vt − 4vs − v². Under independent uniform deviations from −.05° to .05° a .1° change reverses with probability 1/24 (the unit simplex volume in four dimensions). Thus multiply its sign by 11/12 in the expected gain. This symmetry model is illustrative. [A separate check](drift_recount.py) reconstructs the published and witness results from shared microdegree corrections and rational squared losses. [The roster calculation](drift_roster.py) independently matches the strict upper bound in every run.

## What if early angles also changed?

The **post-result** supplement allows errors up to and including .05° in the input readings too. It deliberately gives the predictor incompatible advantages. For each row we try every permitted earlier sign, geometry sign and later outcome separately. With the printed roles fixed this gives at most 12 wins and +.014018 mean gain. The bound passes all four conditions. Whether a single table can do so is unresolved.

We also rebuilt all possible target pairs from the original track filters and recovered every published key, chosen pair and target at printed precision. Each separation can change by .1°. For the minimum of the six separations across both early minutes, below 14.9° is excluded and at least 15.1° is secure. The geometry is a signed sum of four cosines. Its error is below .007 since each cosine is 1-Lipschitz in radians. We retain any partner that could reach the strongest guaranteed lower bound on absolute projection. The date-level bounds use the following counts.

* Of 1,050 scored rows, 1,033 remain eligible under all such changes. Seventeen published rows can be treated as optional, and eight additional rows enter the outer set.
* All 23 dates retain mandatory observations. For each date, sort optional gains from best to worst and try all prefix lengths, including none.
* The resulting bound is +.015031 with 12 wins. It establishes no improvement. The new pairs, signs and eligibility decisions may conflict within and across rows.

## When a common angular trend cancels

[Tracking](whale-minutes/listen.py) estimates directions in 60 s windows centred every 30 s. [Table construction](whale-minutes/tables.py) linearly interpolates unwrapped directions to t = 60m + 30 seconds. The first or last knot would be reused outside that span. But the parent's first + 150 ≤ 60(m+3) is exactly first ≤ t. The final stored minute index is below floor((last + 30)/60), ensuring its centre is at or before the last knot.

Across every issued quartet and measured target, **zero** required centres fell outside the track's span. An additive linear angular trend at the knots therefore interpolates to the same shift at each track's common centre. All relative differences cancel it. Rates of ±.2° and ±1° per minute changed zero contrasts, separation decisions, predictions or outcomes. This assumes the same linked tracks and unwrap paths. Different click times within a detection window, nonlinear motion, tilt, rounding after rotation and selection from raw detections need separate checks.

## Replay

From this fork commit, Bash and Python 3.10+ with assertions enabled. The reported paths use only the standard library. The unneeded conditional search in [drift_margin.py](drift_margin.py) would require SciPy if its trigger passed. Both parent files have pinned normalized digests. All 98 table checks use the original bytes.

```sh
set -eu
tmp=$(mktemp -d)
ref=bcb7c70f08d367d6743dccbf48f2cb876bf4d696
git fetch --no-tags https://github.com/levdikpavel/whales2human.git "$ref"
git -c core.autocrlf=false archive "$ref" experiments/pair-drift/{score.py,inputs.sha256} | tar -xf - -C "$tmp"
git -c core.autocrlf=false archive 3289430c3b0058be0a6d883a936d252bcb5b78f3 experiments/whale-minutes/{days.csv,recorders.csv,whales,minutes,recordings} | tar -xf - -C "$tmp"
python3 -E -B experiments/drift_resolution.py "$tmp"
python3 -E -B experiments/drift_margin.py "$tmp"
python3 -E -B experiments/drift_roster.py "$tmp"
```

[Whale minutes](../tools/whale-minutes.md) from @lemonleks with tracking by @abarsegov. [SADEON](https://doi.org/10.25921/0ysj-0c90) and [S-AEON](https://doi.org/10.25921/3xxc-dy12) by UNH, JASCO and the ADEON and AEON teams via NOAA NCEI. [SADEONP](../SOURCES.md#sadeonp-adeon-hourly-marine-mammal-presence-spreadsheets-and-ctd-metadata) day context by Bruce Martin and Jennifer Miksis-Olds, CC BY 4.0. Derived tables only.

The 1,775 issues without follow-up remain unscored. The same animals may recur, nearby recorders can overlap, later evidence enters tracking and day selection, and a change of angle is not a direct measure of social response. No new observations, confirmation of identity or claim about reception.
