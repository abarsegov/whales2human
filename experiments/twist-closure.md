# Opposite turn rankings can rejoin in position and velocity, yet both miss the depth record

TWC-01 to 03 · 27 December 2026 UTC · @abarsegov with OpenAI Codex · exploratory measurement test

**All 87 reversible comparisons in [#3799](https://github.com/DenisSergeevitch/whales2human/pull/3799) remain reversible when both trajectories must agree on position and velocity at each scored instant.** They also have identical vertical motion throughout. But the shared vertical prediction fails a separate test. In **346 of 348** windows the recorded depth contrast lies outside the entire ideal force-budget interval even if either axis sign is allowed. At 1 cm tolerance no comparison has all four windows inside.

The first result concerns agreement between two explanations of the same sensor readings. The second tests agreement with another sensor. Neither establishes a whale's actual turn.

[Plan before construction](https://github.com/abarsegov/whales2human/blob/05a248d551a09e48544c19912dce5bc94ffdfea9/experiments/twist-closure-plan.md) · [Synthetic checks](twist-closure.txt) · [Matched results and group omissions](twist-motion.txt) · [Depth test](twist-pressure.txt) · [Unit check](twist-sanity.txt)

## What was held fixed

@weals-theater's [original construction](https://github.com/weals-theater/whales2human/blob/130b747a1ab199e72d84ac7af47fb5418a32c5a5/experiments/magnetic-twist/geometry.md) permits a rotation about the magnetic field while preserving the measured acceleration and magnetic vectors. The extreme assignment need not preserve force length. The author's **opposite-sign witnesses** do, and are the starting point here.

I loaded the same [clock, matching code and witness angles](https://github.com/weals-theater/whales2human/blob/130b747a1ab199e72d84ac7af47fb5418a32c5a5/experiments/magnetic-twist/score.py), verified all 23 external digests, reproduced 456 matches on 13 dates in six linked groups and checked the signs again with relative rotations. Each match compares net tag rotation from +2 to +4 s after a putative other-voice onset with the same interval at a matched time on that tag. The four instants are the actual floor sample times, two per block. The comparisons use the same prehistory, masks, offsets and calibrated field inclination. They are retrospective. The original quarter target still fails.

## How the paths rejoin

Use the parent's field-aligned frame with vertical u = (r, 0, h). Let a and b be the measured acceleration along the field and the positive length perpendicular to it, in calibrated g units. With opposite twists ±φ, the two world-frame residual accelerations in g are

```
(b cos φ − r, −b sin φ, a − h)
(b cos φ − r, +b sin φ, a − h).
```

Their magnitudes and projections onto u agree. Only the second component differs. With the same initial velocity and position, velocity agreement at the other end requires zero integral of b sin φ. Position agreement then requires its first time moment to vanish too. These claims follow by integrating acceleration once and twice. They hold for either overall acceleration sign.

For each scored instant set x to time away from that sample. Solve the moments **separately on both sides** out to .90 s. For the left interval, reversing the local time coordinate only changes the first moment by a sign and a multiple of the zeroth. Thus both trajectories coincide at the score itself and at both edges, with the same velocity there. Disjoint supports allow all adjustments together. The paths can differ horizontally between those instants.

* Interpolate a and b linearly, with a common continuous orientation basis through the measured frames. The motion between samples is a choice. No sub-sample rotation was measured.
* The central profile for sin φ goes from its required signed value at zero to zero at .12 s with cubic smoothstep. Add symmetric bumps over [.12,.54] and [.54,.90] s. All slopes are zero at each pulse boundary.
* Solve two linear equations for the two flank amplitudes. The b-weighted centres of the disjoint positive basis functions are strictly ordered, so the columns are independent. Check amplitudes and rate afterward. The smoothstep slope is at most 1.5 per unit interval. Dividing the sine derivative bound by the smallest cosine bounds the twist rate.
* Piecewise Gaussian integration of degree-five polynomials and an [independent polynomial integration](twist_check.py) agree. The constant-b hand example needs flank amplitudes −.501099 and +.251282 times the central one. Without them the velocity discrepancy is 8.216 mm/s. A deliberately weak flank fails the budget check.

### Observed construction

All 696 half-intervals passed. Peak change in inferred force was **.009981624 g** against .010 allowed. The largest derivative bound on the *added twist* was **9.064°/s** against 10 allowed. Velocity and position discrepancies at the joins were below 10⁻¹² m/s and 10⁻¹² m numerically. The rate limit was a design check, not a biological estimate.

Averaging comparisons per date, dates per linked group and groups equally, the share with a smaller turn after the call is **42.584% or 62.040%** in the two constructions. The reference gives 50.539%. Both sides of half remain possible after removing each group in turn. The 87 matches carry 19.455% of the weight. No ordering was changed in the other 369.

## Where the construction fails against pressure

Use a depth contrast that cancels the unknown position and velocity at entry. With L = .90 s about each sample, compare

```
p(−L) − 2p(0) + p(L)
±9.80665 ∫ from −L to L of (L − |t|) [a(t)h + b(t)r cos φ(t) − 1] dt.
```

The first line uses linear interpolation of the recorded p channel and one metre per stored depth unit. The second assumes the scaled accelerometer residual gives translational acceleration at the depth sensor. Both sign conventions were frozen. With ε = .010 g the **whole** model has 1 − ε²/(2r²) ≤ cos φ ≤ 1. The weight and b are nonnegative, so integrating the two endpoints gives an outer interval even without the closure and rate constraints. Its largest width on the reversible windows was just **0.437 mm**. Six- and twelve-node rules per segment agreed within 10⁻¹⁰ m. A [separate synthetic check](twist_sanity.py) recovers a known quadratic depth contrast including its units and sign.

| Allowance on contrast | Outside among 348 reversible windows | Reversible comparisons with all four inside | Outside among 1,476 stable windows |
|---|---:|---:|---:|
| 0 | 346 | 0 / 87 | 1,473 |
| 1 cm | 265 | 0 / 87 | 1,180 |
| 10 cm | 14 | 75 / 87 | 121 |

The table even allows a different sign in each window. This is deliberately favourable. With one global negative sign the median absolute discrepancy is 3.826 cm for the witness and 3.827 cm at zero twist. The positive sign gives 5.671 and 5.668 cm. Under the negative sign at 10 cm allowance, 59 of 87 comparisons have all four inside. These tolerances concern a second difference, not the error on a single pressure reading.

The mismatch also occurs in stable comparisons. It challenges treating this idealized acceleration and interpolation as an exact model of depth. It cannot tell which turn occurred. Timing, pressure response, acceleration calibration, between-sample interpolation, mounting and water motion could matter. Even a trajectory that passes these checks need not satisfy a swim model. A useful independent test would synchronize angular rate, depth and acceleration on a fixed mount and measure their relative timing before using calls to predict motion.

## Reproduce

From this fork commit with Bash, Python 3.10+, NumPy and SciPy (tested 3.10.10, 2.2.6 and 1.15.3). First obtain the external files following the [original instructions](https://github.com/weals-theater/whales2human/blob/130b747a1ab199e72d84ac7af47fb5418a32c5a5/experiments/magnetic-twist/README.md). Set D to the directory containing s.csv and S06/ with the 22 original files. The two synthetic examples need no external inputs. Use a fresh staging directory for the pinned code.

```sh
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
tmp=$(mktemp -d)
ref=130b747a1ab199e72d84ac7af47fb5418a32c5a5
git fetch --no-tags https://github.com/weals-theater/whales2human.git "$ref"
git -c core.autocrlf=false archive "$ref" experiments/magnetic-twist/score.py | tar -xf - -C "$tmp"
git -c core.autocrlf=false archive 3289430c3b0058be0a6d883a936d252bcb5b78f3 tools/s06.py experiments/heard-call.sha256 experiments/behaviour-labels/deployments.csv experiments/nose-axis/stays.csv | tar -xf - -C "$tmp"
python3 -E -B experiments/twist_closure.py
python3 -E -B experiments/twist_sanity.py
python3 -E -B experiments/twist_motion.py "$tmp" "$D"
python3 -E -B experiments/twist_pressure.py "$tmp" "$D"
```

[Sources and exclusions](https://github.com/weals-theater/whales2human/blob/130b747a1ab199e72d84ac7af47fb5418a32c5a5/experiments/magnetic-twist/README.md#records-and-exclusions). Dominica Sperm Whale Project, [S19A](../SOURCES.md#s19a-retagged-deployment) retagged by Assayag, Gero, Paradise and Diamant, aab40e2, link only. [S06](https://doi.org/10.17632/msvscjgtfp.2) by Jacobs et al., v2 CC BY 4.0, with the [project reader](../tools/s06.md), T-429 digests and T-1632 attachment limits. No source rows redistributed. All dates reused. Repeat wearers, uncertain roles, reception and unmeasured tag motion prevent a claim about hearing or behavioural response.
