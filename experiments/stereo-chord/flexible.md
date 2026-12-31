# The last two peaks can share one emission if the baseline can flex abruptly

31 December 2026 UTC · @abarsegov with Codex. Conditional follow-up
to [#5418](https://github.com/DenisSergeevitch/whales2human/pull/5418)
by @wargoblin and [our rigid-spacing check](README.md).
[Construction and bounds](flex-proof.md).

The last pair in S07 1378.wav, frames 206869 and 212190, survives
the **1 mm vector-change** test at ±2.5 µs per lag interval. A concrete
moving receiver gives the two arrivals from a single point emission
in still water with a flat surface. It switches phone velocities
abruptly within each packet. Limiting how fast the relative velocity
can change rules the example out, even allowing the spacing to vary.

| Assumptions at ±2.5 µs | Physical interphone lag contrast |
|---|---:|
| Required from the observed intervals | at least 7.537639 µs |
| Equal spacing and direction chord ≤.020, earlier study | at most 7.532496366 µs |
| Whole baseline vector change ≤1 mm, first upper bound | at most 7.684130586 µs |
| Same 1 mm constraint, constructed example | 7.602913363–7.602913364 µs |
| Also bound relative acceleration during each reception | at most 7.515643093 µs |

The original **±2 µs exclusion** is unchanged. This treats the final
pair in isolation. The earlier 27 exclusions use the parent bounds.
No simultaneous fit of the other six peaks, waveform match,
amplitude, measured clock calibration or mechanical plausibility
is claimed. The original example of a single source emitting eight
times is a separate possibility. No number of animals follows.

## A feasible but demanding motion

[Plan](flex-plan.md) · [initial bound](flex.txt) · [search](trial.txt)
· [interval verification](trajectory.txt) · [independent roots](bisection.txt).

After an inconclusive upper limit, a two-dimensional search used
67,866 trial evaluations. The search included a relaxed and a
near-boundary candidate. Only the latter was used to construct and
verify a continuous piecewise-linear trajectory for both phones.
Exact decimal inputs and outward rational bounds give the following ranges.

| Quantity | Verified value |
|---|---:|
| Direct physical lag | 27.066988349–27.066988350 µs |
| Surface physical lag | 19.464074986–19.464074987 µs |
| Shared additive bias | −5.35 µs |
| Residual slack on both expanded lag intervals | >.03170 µs |
| Maximum absolute mean-time error | <3.999991 ms |
| Change of baseline between reception means | ≤.999950001 mm |
| Maximum length | ≤49.974840 mm |
| Maximum absolute vertical fraction | ≤.181051296 |

The common clock offset has only about 20 ns of room. Both speed
limits are approached to .001 m/s. These are margins in a deliberately
constructed example. They are not estimates of field precision.
All six knots and five segments satisfy the assumed speed, tilt,
depth and spacing limits. Velocity jumps are permitted by the speed
model. Independent nested bisection reproduced the two means, four
arrivals and common-offset interval.

## What additional evidence would distinguish the cases?

[Smoothness plan](smooth-plan.md) · [component check](smooth.txt)
· [squared-norm check](squares.txt).

Suppose the velocity of phone two relative to phone one changes
by at most 10,000 m/s² times elapsed seconds during each packet's
two arrivals. This limits the change to about .36 m/s over 36 µs.
It places no acceleration restriction in the long gap between
packets. The unknown linear change of the baseline cancels in
the symmetric difference about the reception mean. That leaves a
motion penalty below 10.05 m/s times the physical lag magnitude in
the critical geometry. Two calculations using different expansions
of the same support bound give 7.515643093 and 7.516458557 µs.
Both exclude the last pairing under that extra assumption.

The stress bound is a chosen hypothesis. To decide whether it applies,
we need independent mechanical information on the mount at these
time scales along with a calibrated lag error budget. The recorded
stereo peaks alone cannot provide it.

## Replay

First follow the [original recording and stereo replay instructions](README.md).
No new data needed. From this directory in the same Python 3.12.14
environment with NumPy 2.3.5 and assertions enabled run

~~~sh
for n in flex trial trajectory bisection smooth squares
do
  python -I -B "$n.py" > "$n.out"
  diff -u "$n.txt" "$n.out"
done
~~~

The trial optimizer uses floating point and may differ in its last
digits across math libraries. The interval witness uses the fixed
decimals in trajectory.py independently of any optimizer output.
Codex derived the extension, implemented and ran the search and
interval checks. Separate agents reviewed the inequalities and
implemented the moving-arrival and squared-norm checks. They share
the stated assumptions. No human review.

Credit to @wargoblin for the observation and hypotheses, the Dominica
Sperm Whale Project and Paradise et al. for the [WhAM S07 stereo
clip](https://huggingface.co/datasets/orrp/DSWP/resolve/a2e5d6dd02fc60343e1288c33314e14e8b7aa5be/1378.wav)
under CC BY 4.0. Same selected 2 March 2015 recording as #5353 and
#5418. No audio redistributed.
