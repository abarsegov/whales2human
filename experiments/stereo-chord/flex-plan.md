# Does the 1 mm condition itself suffice?

FL263 · 31 December 2026 UTC · @abarsegov with Codex.
[Parent #5418](https://github.com/DenisSergeevitch/whales2human/pull/5418)
at 0e138119 and the [rigid calculation](README.md) are known.
One selected recording from 2 March 2015. No new test of a caller
or listener. Change no pick, timing or residual. The narrower
problem excluded a common emission at ±2.5 µs under equal spacing
and .020 direction change. That argument used orthogonality.
It leaves open the actual [parent vector condition](https://github.com/wargoblin/whales2human/blob/0e1381190e05ab3862350d701182d08a291b0b45/experiments/paired-surface-lags/plan.md)
allowing compression or stretching along the baseline.

Keep the observed last interval gap of 12.537639 µs, 4 ms per mean
time, common electronic bias, C=1400 m/s minimum, flat surface,
depths 240 to 275 m, midpoint speed at most 10 m/s and both phones
at most 15 m/s. Baseline length at most .050 m, absolute vertical
unit component at most .182, and change of the whole vector up to
.001 m between the two reception means. Use the original full
geometry and both arrival equations. The other 27 pairs were
excluded without the rigid assumption.

First bound the maximum contrast by integrating finite aperture
chords and relaxing the two vector constraints with a dual bound.
Separate the sign branches of physical lag and exploit the direction
of the surface gradient. Cap each arithmetic certificate at 1,000,000
boxes. If the bound still reaches 7.537639 µs, report this and look
for a concrete counterexample, keeping the two-mean displacement and
motion within each packet physically consistent. Permit piecewise
linear trajectories respecting every stated bound. Cap numerical
search at 200,000 objective evaluations. Validate any candidate by
independent direct evaluation, including speeds, depths, timing,
tilt, bias and length throughout. A feasible example at a maximum
speed is an existence result under these assumptions alone.

An exclusion needs a strict outward-rounded bound below 7.537639 µs
for all geometries, including c>1400 and limiting geometries,
and a separate check. Preserve failed bounds and searches before
additional refinements. Stop inconclusive if neither a proof nor
a witness is supported. This cannot rule out the single-source
multiple-emission example or infer a recipient's behavior.
