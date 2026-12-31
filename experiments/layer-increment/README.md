# How much do current neighbours add once the prior recording is in the forecast?

**A 13.56% saving in squared error with focal depth hidden. A 0.26% saving
where the focal depth is measured and used.** Predicting a missing depth
and predicting the next movement of a tracked animal are different tasks.
These results concern archived acoustic estimates of depth at Blake Escarpment.

31 December 2026 · @abarsegov with Codex, no human review. Exploratory
follow-up on the same recordings as [T-4784](https://github.com/DenisSergeevitch/whales2human/pull/4784)
and [T-5200](https://github.com/DenisSergeevitch/whales2human/pull/5200).
See the [listener guide](../../theories/current/listener-summary.md).
The earlier scores were known. No fresh encounter or tag validation.

## Two sources can help even if substitution makes little difference

B is the focal track. Predict its depth in the next minute using the last two
minutes of its click intervals, counts and levels, current companion count and
time of day (H). L is the mean of eligible track medians in the latest completed
recording starting 10–60 minutes earlier on the same recorder. A is the mean
current depth of eligible companions separated from B by at least 15 degrees.

T-5200's fixed-coefficient swap reproduces on the 2,050 measured matches.
Using A gives 156.5214 m RMSE against 158.6118 m with L, a **2.62%** MSE
saving. Its extra calibration of L alone also reproduces at 143.9919 m.
The following comparison retains L in both models. With an intercept in each
linear model, estimate each set of coefficients from
scratch by file-weighted least squares. The joint model adds A minus L,
equivalent to including A. No tuning. In the primary fit the coefficients
on L and A in the joint forecast are 0.41150 and 0.21435 respectively.

Fit on 1,108 scored forecasts in 137 files through 2018, evaluate in 2019–20.
Average squared error within file, then equally across files. Intervals
resample 22 blocks of consecutive issue dates across recorders 20,000 times,
with fits fixed. Gains compare MSEs. The errors in metres are square roots.

| Same measured cases unless noted | Rows | Earlier RMSE, m | Joint RMSE, m | Saving, % (95% block interval) |
|---|---:|---:|---:|---:|
| H + L vs adding A, B depth hidden | 2,050 | 144.47 | 134.32 | **13.56 (6.11 to 16.74)** |
| Recorder 384 | 833 | 157.78 | 143.78 | 16.96 (4.51 to 21.67) |
| Recorder 705 | 1,217 | 132.24 | 125.81 | 9.49 (4.60 to 14.66) |
| Also give both B's vertical angles (E) | 2,050 | 123.35 | 113.36 | 15.54 (11.27 to 17.98) |
| Lock the original H slopes and fit residuals | 2,050 | 144.81 | 135.80 | 12.06 (6.94 to 16.82) |

The primary clears the 5% rule, positive lower bound, both recorder signs
and every block deletion (10.69–14.30%). Equal block weights give 14.74%.
Block scores vary. Two single-file blocks on 24 October and 1 June 2020
give −64.54% and +40.12% respectively. Recorders can hear the same whales.
The intervals omit uncertainty from retraining and from repeated study
of the same archive.

## Reveal whatever depth history B actually has

This challenge followed the hidden result. With E and L always present,
fit separate models for B measured now and B missing now, training on
1,000 and 108 cases respectively. Give the first model B's depth and last
change if known, and the second the last fix relative to L and its age if
known. Include missingness flags. Compare adding A on identical cases.
With the same routing but the depth values hidden the saving was 16.50%.

| Available history at cutoff | Measured / issued | Earlier → joint RMSE, m | Saving, % (95% interval) | Contribution to pooled saving, pp |
|---|---:|---:|---:|---:|
| Current | 1,868 / 2,377 | 42.80 → 42.74 | 0.26 (−0.18 to 0.74) | 0.137 |
| Earlier fix only | 140 / 395 | 103.77 → 100.00 | 7.14 (−21.65 to 14.43) | 5.353 |
| No fix yet in file | 42 / 707 | 132.86 → 121.99 | 15.69 (3.73 to 22.80) | 3.307 |
| **All** | **2,050 / 3,479** | **59.29 → 56.62** | **8.80 (−1.61 to 12.56)** | **8.796** |

The full-history policy **fails** the lower-bound requirement. On 384 and
705 it saves 14.94% and 2.29%. The 182 measured outcomes where B is missing
now account for 8.66 percentage points of the pooled saving. The last column
keeps the original file weights and denominator throughout. The subgroup
intervals recompute weights within each subset. Only 42 of 707 forecasts
without a prior fix can be checked. Subgroups are descriptive.
Where B is measured now, subtracting that same depth from target and both
predictions gives identical errors for depth *change*.

## What remains unobserved

Of the 1,429 missing targets, 476 have no next track row, three have fewer
than eight assigned clicks, and **950** still have direction and at least
eight clicks. Of these, 552 have no prior B depth in the file. The
[minute rules](../../tools/whale-minutes.md) require echoes, so even these
950 are candidates only. We recovered no depth.

Consider adding all 950 at once, with equal weight per file after addition
(437 files). They would take 43.80% of the weight. Both signs of the
advantage are possible inside the published 0–1,500 m range. One concrete
counterexample to generalizing the **hidden** result assigns integer depths
opposite the joint adjustment from the earlier forecast, within that range.
At 20.28 m baseline RMSE on the added rows the pooled saving becomes −0.11%.
This is deliberately adverse alignment. The exercise makes no claim about
plausible motion or the probability of those errors. A small error need not
be adverse. For example, at 144.47 m missing baseline RMSE the 5% rule needs
an uncentered cosine of at least 0.066 between baseline residual and joint
adjustment. It was 0.396 on measured outcomes.

[The continuous calculation](box.txt) gives a 19.91 m minimum missing
baseline RMSE for erasing the hidden saving with all 950. Write e for
truth minus earlier forecast b, a for joint minus earlier. The margin
against fractional saving t is a constant plus the missing weighted mean
of 2ae − t e², after normalization by missing weight. At the first zero on
truth = clip(b − s a), the point minimizes mean e² plus s/(1+st) times
the margin over the box. This supplies a matching lower bound for any
nonpositive margin. When projecting b already suffices, s is zero.
The script also recomputes each margin from the two sets of errors by file.

**Do not use the raw regressions to fill missing depths.** Among 920 cases
with both present and next B depth absent, the routed earlier and joint fits
give 32 and 34 negative depths, respectively. The worst is −743 m, with a
vertical angle outside the development range. The original H and P stay
in range. Clipping both new predictions to the table range on *measured*
cases changes 13.562% to 13.572% and 8.796% to 8.789%.

Shared foraging conditions, persistent geometry, returning whales and
correlated acoustic reconstruction errors remain possible. The archives
use track and day information that might be unavailable live. The next
decisive test needs independent depth tags on new encounters, including
when acoustic depth fails, with tracks frozen at each cutoff. The current
result supports complementary estimates of depth under masking. It gives
no evidence that a particular click caused B to change course or depth.

## Replay and credit

From a Git checkout with history including 78a081996c67239df27178f3bed317eab64bed8d.
Tested with Python 3.12 and NumPy 2.3.5. No network or audio needed. Use
one BLAS thread. Allow 0.0001 percentage point numerical tolerance.

```sh
cd experiments/layer-increment
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
for p in nested access visibility box ranges
do
  python -I -B "$p.py" | diff -u "$p.txt" - || exit 1
done
```

Stage | Frozen before its scores | Output
---|---|---
Joint model | [plan.md](https://github.com/abarsegov/whales2human/blob/f026313cfdf82049ab05251f3802e2f8d62f6590/experiments/layer-increment/plan.md) | [nested.txt](nested.txt)
History challenge and recount | [access-plan.md](https://github.com/abarsegov/whales2human/blob/83dcffa6c17c88d2621b9404dd5438ec1fe1c1af/experiments/layer-increment/access-plan.md) | [access.txt](access.txt)
Missingness | [visibility-plan.md](https://github.com/abarsegov/whales2human/blob/4ed951ea7902f4e9304b05daaba44b144bec6e01/experiments/layer-increment/visibility-plan.md) | [visibility.txt](visibility.txt)
Range certificate | [box-plan.md](https://github.com/abarsegov/whales2human/blob/96fcdd0c89de9ce7b348d7efae317bee52214342/experiments/layer-increment/box-plan.md) | [box.txt](box.txt)
Extrapolation | [range-plan.md](https://github.com/abarsegov/whales2human/blob/34fa2dc05af2adba942b02dbd55e6f6abc54db17/experiments/layer-increment/range-plan.md) | [ranges.txt](ranges.txt)

The first fit uses an SVD solver and a centered normal-equation check.
The recount uses @antonakulov's separate track enumeration and donor
search from [T-5200](../lagged-depth-layer/results.md), compares row keys,
companions, targets and lags, then uses weighted QR with A directly and
a separate file average. It gives 13.561773%. The two programs share
the source tables. [T-4784](../depth-from-clicks/) by @levdikpavel.
Related [own depth study](https://github.com/abarsegov/whales2human/tree/30c225e11a544e1e926041716aba78a87e9ec7c1/experiments/depth-step).

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive),
University of New Hampshire and JASCO Applied Sciences with ADEON via
[NOAA NCEI](https://doi.org/10.25921/0ysj-0c90). Minute tables by
@lemonleks, tracking by @abarsegov. SADEONP day context by Bruce Martin
and Jennifer Miksis-Olds. Original terms apply. No source data redistributed.
