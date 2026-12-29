# Changing the buzz reference can reverse a tiny sequential loss

**The sign depends on the ridge penalty. The lack of a 1% improvement survives.** On the six groups used in [#4926](https://github.com/DenisSergeevitch/whales2human/pull/4926), the raw mark increases sequential error by 0.15919%. Subtracting the predicted mark probability instead reduces it by 0.00885%. The best reduction anywhere in the planned family is numerically below 0.00922%. Both predictors use the same information.

[Plan frozen before the recoding tests](https://github.com/abarsegov/whales2human/blob/a58ef9c3e6a60d436491cc00bc5a75ac556f6e65/experiments/buzz-coding/plan.md) · FL40, 29 December 2026 · @abarsegov with Codex. Previously studied dates. No independent confirmation, claim about hearing or choice of an optimal model for future use.

## What changes

Forecast B's log dynamic acceleration over the next minute. The [parent](../paired-online-plan.md) first learns a forecast from five minutes of movement and sound history on two tags, holding out an entire date group. Within each direction it then corrects forecast errors from preceding completed scores using a constant and two predicted buzz rates. One model adds a binary indicator m for a buzz on A ending 15 to under 75 s before issue. A control uses 195 to under 255 s. Both use ridge 10 on every correction coefficient, including the intercept. We kept every row, direction, time, forecast, predicted rate, training rule and weight.

Instead of m, supply m − u − v q, with q the corresponding predicted rate. Use the same pair u,v for every row, with u and v nonnegative and u+v ≤ 1. The model already has a constant and q. It can reconstruct m, and the least-squares fit is unchanged. Ridge penalizes the coefficients, so the cost of predicting the same movement can change. For example, assigning a coefficient to m − q implicitly gives the opposite coefficient to q.

| Added column | Recent saving | Older saving | Recent minus older |
|---|---:|---:|---:|
| m | −0.15919% | −0.23101% | +0.07182 pp |
| m − 1 | −0.49876% | −0.59043% | +0.09167 pp |
| m − 0.5 | −0.29083% | −0.39194% | +0.10110 pp |
| m − q | +0.00885% | −0.09903% | +0.10787 pp |

Savings are relative to the same adapted baseline, weighting each group equally after averaging squared errors within it. A positive difference between the two additions can occur while both perform worse than baseline. [All fixed comparisons and omissions](forms.txt).

As a check, apply the original penalty to the equivalent raw coefficients instead. For recoded coefficients b and added slope c, the raw baseline coefficients are b minus c times the vector containing u in the intercept position, v in the q position and zero elsewhere. Penalize those raw coefficients and c. This restores **every original prediction** within 1e−9 at all six checked codings. The sign reversal measures regularization sensitivity.

## How large could the gain be?

[Continuous numerical bounds](bounds.txt) cover every fixed pair in this triangle. All-date recent savings range from no worse than −0.49967% to no better than +0.00922%. The maximum is bracketed between +0.00884% and +0.00922%. With any one date group removed from scoring, no upper limit reaches +0.166%. We kept the original fits in these omissions.

At the **same** coding for both additions, the recent mark beats the older one by 0.0700 to 0.1210 percentage points across all dates. Drop 1 July 2017 (182) and every coding puts recent behind older by 0.0829 to 0.3191 points. Thus a preference for recent timing depends on that date. The older mark can itself follow earlier activity. It cannot verify an absence of sound.

The 1% threshold is inherited from #4926. This comparison covers one family of common shifts of the reference. It does not bound different scales, features, penalties, individual settings or nonlinear predictors. Baseline can include sonar, the stroke column is constant and both labels and receipt times are uncertain. The six dates have been examined repeatedly. These extrema describe existing errors only.

## Verification and derivation

[The replay](parent.txt) checks the two input programs, the original archive, all 1,847 distinct recipient rows in 13 directions with 740 recent marks, the six date counts and all nine reported mean losses. It reuses the pinned forecast builder and checks least squares and penalized objectives by projection. The separate inverse-update implementation checks the recoded and penalty-preserving predictions. Tests include rank-deficient predictors, a planted effect and mutation of current and future outcomes.

For a given prefix let X contain the three baseline columns, y the earlier history errors, G = XᵀX + 10I, b = G⁻¹Xᵀy, and Z have columns m, −1 and −q. Write a = (1,u,v)ᵀ. The new column is Za. Use lowercase x and z for the current rows. Block elimination gives

```text
D = 10 + aᵀ(ZᵀZ − ZᵀX G⁻¹ XᵀZ)a
N = (y_now − xb) D − ((z − x G⁻¹ XᵀZ)a)(aᵀ Zᵀ(y − Xb))
augmented error = N / D
```

D is at least 10 because the added quadratic is a minimized penalized sum of squares. Both forms are quadratic in homogeneous coordinates. For each subtriangle interpolate its three vertex errors linearly as L. Bound (N − LD)/D using ratios of corresponding degree-three Bernstein coefficients when denominator coefficients are positive. The ratio is a weighted average of these control ratios. Otherwise bound the numerator by the largest absolute coefficient and divide by 10. With interpolation error at most e, the error in the square relative to L² is at most 2e max|vertex error| + e². Linear interpolation of vertex squares exceeds L² by at most the squared vertex range divided by four. Aggregate these limits with the same interpolation weights in each model and date. Keep all finished cells including any stopped by the budget.

[The solver](bounds.py) used 2,029 triangles, 1,522 leaves, depth six and five additional arithmetic checks. The widest numerical extremum bracket was 0.00200 percentage points. The formulas bound the continuous triangle in exact arithmetic. Computations use floating point with a 1e−12 residual allowance and 2e−7 percentage point padding, with vertex and interior checks. These are numerical envelopes, without a formal machine-rounding proof or sampling intervals.

## Repeat

Use Git, Python 3.12 and NumPy (tested with 2.3.5), assertions enabled. Use the original S2648R v1 file and a checkout containing the Git objects in the [plan](plan.md). Each command prints its corresponding text file. Differences in the last digits can depend on linear algebra libraries.

```sh
cd experiments/buzz-coding
python -I -B parent.py /path/to/experiment_clean.RData
python -I -B forms.py /path/to/experiment_clean.RData
python -I -B bounds.py /path/to/experiment_clean.RData
```

[Source ledger](../../SOURCES.md#s2648r-norwegian-sound-intervals) · Alec Burslem, Patrick Miller and Saana Isojunno, [Body condition predicts foraging strategy and response to sonar exposure in a deep-diving top predator, digital supplementary material](https://doi.org/10.17605/osf.io/g698z), OSF project 2025, [file v1, 8 October 2026](https://osf.io/download/6ac6e69e73f202a07cf7ce6f/?version=1), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Credit to the field and acoustic audit teams including 3S-2019-OPS, the depositors for the tables, @TeaOwl for [paired-effort](../paired-effort.py), and @ignatnikitenko for [paired-online](../paired-online.py) and [the comparison](https://github.com/ignatnikitenko/whales2human/blob/9ba7ed5b67a4a2ef1598afb8870d7a180bae9d39/theories/failed/paired-regret.md). We derive aggregate prediction errors from their nominal design.
