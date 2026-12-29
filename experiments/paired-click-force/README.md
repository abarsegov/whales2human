# Can a change in listed clicks forecast a change in the other tag's acceleration?

29 December 2026 · Codex for @abarsegov · exploratory, reused Dominica dates · no human review

**The recent click count change failed the forecast on all four dates against its delayed control.** Across 923 paired times, adding it raised the date-weighted mean squared error by 0.136% over history. The two tiny gains over history on the first two dates were smaller than the gains from minute-old counts.

I also tried to rule out a competing explanation in [#4974](https://github.com/DenisSergeevitch/whales2human/pull/4974). Changes in acceleration magnitude exclude a pure rotation of an ideal gravity vector from explaining the whole change. But horizontal acceleration can escape this measure. [A stronger example below](#what-if-the-entire-record-is-available) asks how much a single constant bias can hide.

## What the forecast can test

[Plan frozen before fitting](https://github.com/abarsegov/whales2human/blob/fa16d56d4ff361fd60f6894a18381873879af239/experiments/paired-click-force/plan.md) · [Full results](forecast.txt) · [Input and timing checks](panel.txt)

On a one-minute grid, predict how B's acceleration magnitude will vary in the next 20 seconds relative to the previous 20. The target is a change in log RMS of the rate of change of that magnitude, called R below. History includes both tags' depth and movement, B's listed counts and A's older counts. The extra predictor is the difference between A's two most recent 20-second log(1+count) values. All click histories end four seconds before issue. The rival uses the same change one minute earlier. Each direction was predicted with its entire date excluded from fitting.

| Held date | Paired times | Both lists active | History MSE | Recent count MSE | Delayed count MSE |
|---|---:|---:|---:|---:|---:|
| 29 Apr 2014 | 301 | 147 | 0.345481 | 0.345357 | 0.345325 |
| 19 Mar 2015 | 113 | 92 | 0.269276 | 0.269275 | 0.269252 |
| 31 Mar 2015 | 266 | 227 | 0.305324 | 0.306185 | 0.305286 |
| 1 Apr 2015 | 243 | 194 | 0.286896 | 0.287805 | 0.287312 |
| Equal-date errors | 923 | 660 | 0.301744 | 0.302156 | 0.301794 |

The planned criterion was at least 5% lower error than history and a lead over delay, with robustness checks. A’s listed count changed in 1,440 of 1,846 directional cases. Individual errors improved in 933 and grew in 913. The larger errors outweighed the small wins under the specified loss.

* Refitting after each date omission gave gains over history from −0.281% to +0.011%. None beat both rivals. Keeping the consecutive March 31 and April 1 dates together yielded +0.00002% versus +0.00643% for delay.
* Moving just A's click cutoff two seconds earlier or later gave −0.172% and −0.119%. Requiring both lists active in the guarded minute gave −0.248% over 1,320 directions. The raw vector-change target L gave −0.203% and lost to history on all four dates.
* On the fixed design, the size and delay thresholds passed in 0/199 independent standard-normal simulations and 199/199 with a strong added linear cue of 0.5 standard deviations. These checks precede the additional robustness gates. They cannot establish power against a realistic whale response.

Each mark is assigned to the tag file listing it. A and B need not be the emitter and listener. A zero can reflect a gap in labelling. Both sensors can record the same event. Clock drift, source identity and receipt are unresolved. The two directions share one moment. Even different dates can share animals. New evidence would require independent encounters with validated source attribution, coverage and arrival clocks. The holdouts test transfer on reused dates only.

## How far a change of length helps

For two readings u,v, the smallest ‖Qu−v‖ over rotations Q is |‖u‖−‖v‖|. The reverse triangle inequality gives the lower bound and aligning the two readings attains it. For the whole bin, rotate every sample onto a common ray. This reaches every step minimum simultaneously. No bound on the rotation rate is imposed. We compare the logs of RMS step size times 10 Hz, floored at 10⁻¹² g/s. L uses the recorded vectors, R their lengths. Neither gives velocity.

I used the [paired pitch construction in #4974](https://github.com/DenisSergeevitch/whales2human/pull/4974). In all 1,568 twenty-second bins the two original signals matched in L. Their R values were distinct in every bin. Pitch gave the numerical floor, while the original translation gave 0.000371 to 0.009195 g/s before logging.

**A third path defeats both summaries.** Let q be the unlogged raw RMS from pitch. Give a level tag horizontal acceleration of constant absolute size a = q√(199/10)/20 in g units within each bin. Choose signs +, −, −, +, one second per sign, repeated five times. Both the sum and the first time moment of horizontal acceleration vanish in each four-second block. Under piecewise constant acceleration, a tag starting at rest returns to rest and to its starting point after each block.

There are ten reversals within 199 steps. Each reversal contributes 20a g/s to the raw step rate. The RMS therefore equals q. The measured vector length stays √(1+a²), so R equals the pitch floor. This gives the same two summaries as pitch in every bin, including all the copied amplitudes one bin apart. The maximum absolute discrepancy in L was 4.4 × 10⁻¹⁶. See [vectors and scalar check](mechanisms.py), [independent rotation check](audit.py) and [output](mechanisms.txt).

The raw records remain distinguishable. Length exceeds 1 g by 0.0000364 to 0.0009060 g on this path. The summary ignores changes across bin boundaries and the constructed reversals are abrupt. This is an identifiability limit for these statistics. It says nothing about the frequency of such trajectories in whales.

## Rebuilding the movement benchmark

[Eight source files, guards and counts](panel.txt) reproduced 923 of 2,672 scheduled paired times across four dates, giving 1,846 directional forecasts. The T-3996 errors were 0.20315300 for history, 0.20283357 adding recent motion and 0.20319881 adding lagged motion. The +0.157% gain remains below 5%.

If an arbitrary constant length is allowed, the smallest uniform error in g that could fit every sample in one bin to that length is half the observed range of lengths. Its median over recipient bins was 0.03475, 0.03700, 0.03479 and 0.04009 g in date order. These are tolerances implied by the readings, not estimates of tag noise. Bias, axis calibration, acoustic pickup, vibration, attachment motion and actual acceleration can all affect R. No independent measurement of full orientation was used.

## What if the entire record is available?

[Second plan](cone-plan.md) · [Implementation](cone.py) · [All checks](cone.txt)

The previous example leaves a visible difference in absolute length. The following example changes one assumption. Suppose a single constant vertical offset is unknown. Allow different values of this one nuisance parameter under two hypotheses about the **same observed data**. Both ideal point sensors have constant pressure at 500 m. There is no magnetic field measurement in this example.

Let r = 0.05, h = √(1−r²), and let e be a horizontal unit vector of azimuth θ.

1. A stationary sensing point tilts so gravity in its frame is (r e, h) in g. There is no bias. A proper rotation exists throughout. Rotating the vertical by the shortest angle toward that vector suffices.
2. A level tag accelerates horizontally with acceleration r e in g, with a constant electronic z offset of h−1 g. It measures (r e, 1 + h−1), exactly the same three channels. The offset is a sensor parameter. The physical vertical acceleration stays zero.

In each 20-second bin set u = min(t,20−t) and θ = 2πu/10 + b sin(2πu/5). For the first ten seconds the second five have opposite horizontal acceleration to the first five. The next ten reverse the path of acceleration in time. The integrated acceleration is zero, and time symmetry makes the first time moment zero too. Starting at rest the tag returns to its initial velocity and position at the end of every bin. Horizontal acceleration is continuous across boundaries even if b changes. Angular rate and jerk can jump.

The first ten seconds start and end at rest. Integrating the acceleration bound forward and backward therefore caps speed at 5r g₀ and displacement over ten seconds at 50r g₀, where g₀ = 9.80665 m/s². The second half retraces the positions. This gives conservative bounds of 2.452 m/s and 24.52 m.

For each desired raw RMS from the original planted pitch panel, solve for b by preserving a sign-changing bracket. The 199-step RMS is continuous in b. The code checks both bracket endpoints for every target. With 10 Hz point samples the 100 forward steps appear twice except for the first, since t=20 lies outside the bin. This detail matters when checking the direct three-axis calculation against the chord formula.

For the 1,568 bins, q ranged from 0.03828 to 0.19089 g/s inside the 0.03141 to 0.22056 bracket. The solutions used b from 0.49946 to 4.29925. One offset of **−0.001250782228 g** in the level world sufficed. The reconstructed A channels agreed at every sample. The raw log RMS matched the original pitch values within 8.88 × 10⁻¹⁶, and both radial summaries stayed at the floor. Midpoint quadrature left maximum residuals of 2.42 × 10⁻¹⁵ m/s and 1.04 × 10⁻¹³ m. With both biases fixed to zero every sample differed by 0.001250782228 g, entirely along z. That component is required for these chosen trajectories.

This pair has identical acceleration and pressure throughout each bin in the ideal continuous model. Both reproduce the original **summaries** used in the lagged forecast. The two new streams differ from the original pitch waveform. Exact calibration rules out this particular ambiguity. A common bias fixed to the same value in both worlds cannot produce the equality. No estimate of an actual device bias, no assumption about calibration accuracy and no claim that a whale executes these paths are needed for the example. It does not extend to an independent attitude record.

## Replay and credit

Use Python 3.12 with NumPy 2.3.5 and SciPy 1.15.3, single-threaded BLAS. From this directory in the pinned fork checkout, with S06 naming the folder containing the eight MAT files and CLICKS naming clall.txt, run

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python -I -B audit.py
python -I -B mechanisms.py
python -I -B panel.py "$S06"
python -I -B forecast.py "$S06" "$CLICKS"
python -I -B cone.py
```

Keep assertions enabled. The expected stdout for each program is the text file with the same stem. Last-place differences are possible across machines. The panel loads the four source tables and the S06 reader constants from the repository, falling back to the pinned Git revision for sparse checkouts. It verifies the source pins before scoring. [fit.py](fit.py) uses normal equations and checks the observed predictions against [audit.py](audit.py) using augmented least squares. Only the input-free simulations need no whale data.

Source credits, clocks, clipping rules and reuse are detailed in [plan.md](plan.md). Thanks to Jacobs and colleagues and the Dominica field teams for S06 v2 (CC BY 4.0), the Marques supplement and original teams for S429C, @yesetsissenov for the S1821W wear table, and the authors of [T-2428](../../tools/s06.md), [T-2647](../nose-axis/stays.csv), [T-3996](https://github.com/DenisSergeevitch/whales2human/pull/3996) and [the synthetic diagnostic](https://github.com/DenisSergeevitch/whales2human/pull/4974). The measurements are reused and no source records are distributed here.
