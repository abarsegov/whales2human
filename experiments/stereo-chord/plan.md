# Does a fixed hydrophone spacing close the final lag gap?

FL244 · 31 December 2026 UTC · @abarsegov with Codex. Conditional
geometry after [#5418](https://github.com/DenisSergeevitch/whales2human/pull/5418)
at 0e1381190e05ab3862350d701182d08a291b0b45. That PR excludes a
direct/surface pair among all eight selected arrivals with ±2 µs
individual slack. At ±2.5 µs its bound leaves the last pair open.
Only ask about the rigid-spacing special case described in its plan.
The same stereo Dominica clip as #5353 and our rate audit. All
published lag intervals, pair decisions and examples known. No
independent test or new behavioral endpoint. Do not change picks.

## Reproduce the observation

Read original S07 1378.wav, SHA-256
62b3b2964da730c0529d15c319b76e39841d2985035aacc0e211f309e081831a.
Recalculate all eight picks and both parabolic lag estimates by
the [parent protocol](https://github.com/wargoblin/whales2human/blob/0e1381190e05ab3862350d701182d08a291b0b45/experiments/paired-surface-lags/plan.md).
Check the 24 travel exclusions and four remaining contrasts, including
12.537639 µs at 206869 and 212190. Reproduce the reported lag cap
for each to 0.000001 µs. Stop on mismatch.

## Coupled necessary bound

Retain homogeneous water, horizontal surface, c≥1400 m/s, midpoint
and phones at 240 to 275 m, speeds ≤10 and 15 m/s respectively,
4 ms per-pick error to phone mean, arbitrary common bias and
individual residuals up to 2.5 µs. At the two means require equal
aperture length b≤.05 m, directions n1,n2 with absolute vertical
component ≤.182 and chord ≤.020. Do not assume an absolute lag bias,
rigid orientation over the full clip or a known source position.

For a common emission integrate along the early aperture chord.
Use the parent's sphere identity for w at the same point, u and v
direct and image gradients. Write s=(u+v)/2, n=(n1+n2)/2, D=n2-n1.
The change of gradient and the allowable absolute lags of the two
phones cannot all be independently maximal. Exploit n perpendicular
to D, s perpendicular to w and |n_z|+|D_z|/2≤.182. Allow the worst
late-chord displacement. Seek an analytic or certified upper bound
on physical lag contrast strictly below 7.537639 µs for the last
pair, separately check all four. Account for c>C and degenerate
limits, give all rounding directions and audit a candidate inequality
independently. Up to 1,000,000 parameter boxes per certificate.
A surviving upper bound is inconclusive, never a witness. Record
failures before any further refinement. This addresses a single
common emission only. Stable mounting, acoustic path and residual
budgets remain hypotheses. Eight distinct emissions by a single
source are a separate question.
