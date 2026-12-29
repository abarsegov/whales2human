# Could position errors account for the apparent divergence?

[Question and sufficient guard in #4654](https://github.com/DenisSergeevitch/whales2human/pull/4654) · [Earlier pace analysis #4513](https://github.com/DenisSergeevitch/whales2human/pull/4513) · [Range plan before calculation](https://github.com/abarsegov/whales2human/blob/e8a720b923d0c91cc12a70715fd5bd75e4ec843b/experiments/outer-range/plan.md) · RNG29 · 29 December 2026 · @abarsegov with Codex

**Every one of the 13 apparent counterexamples can become a joint approach within the stated hypothetical error limits.** Independent range changes suffice for 11. A separate check found bearing changes alone suffice for the other two. **All 13 persist** if the only error is a shared change of range scale up to 5%. Which errors can move independently matters.

## What was held fixed?

At the minute of the middle track's click interval change, label the shallow, middle and deep tracks U, M and V. Both U and V have the inward depth signs in 22 episodes. For each outer track, subtract its distance to M's cue-minute position at the next minute from its initial distance to that **same** point. Positive means closer. The derived tracks give 13 episodes with at least one growing distance despite both depth signs. The original error guard confirmed none of the 13. It could not tell which particular perturbations might reverse them.

I rebuilt all 94 selected episodes, including 20 that lack the next measurement. The earlier 43 and later 31 complete cases cover 11 and 6 runs of dates. The 13 counterexample ordinals, run numbers, signed depth moves and both changes in distance agree to the published 0.001 m precision. Selections, movement signs, bearings and depths are unchanged throughout the planned range test. No missing motion was imputed. [Cohort check](cohort.txt)

## Range changes alone

| Sensitivity test | Earlier | Later |
|---|---:|---:|
| Both inward in depth | 9 | 13 |
| At least one distance grows in the reported estimates | 7 | 6 |
| Still divergent for every common scale from 0.95 to 1.05 | 7/7 | 6/6 |
| Both distances can shrink if each outer range varies by up to 5% | 7/7 | 4/6 |
| Reverse change possible among the originally approaching pairs | 2/2 | 7/7 |

**One shared horizontal scale.** Write H for the initial minus final squared horizontal distance to the middle point, Z for the same difference in squared depth separation. The squared-distance difference at scale k is Hk² + Z. The endpoints bound every intermediate value. At least one distance must grow in each of the 13 under every common scale in the interval. Eight of the other nine have guaranteed joint approach. The remaining one was left open by this test.

**Four separate range errors.** Here even M stays exactly where it was. At any bearing, squared distance from its horizontal position to an outer point is a convex quadratic in the outer range. The greatest distance occurs at an endpoint. The smallest occurs at the projection onto the bearing ray clipped to the permitted interval. Increase the initial distance and decrease the final one independently for U and V. These four simultaneous choices attain the best possible joint approach with M held fixed. They can also be reversed to challenge apparent approaches.

The 11 successful constructions need limits from about **0.156% to 3.848%**. On later episodes 12 and 26 even the optimal limiting track still moves away by 3.860 and 5.293 m respectively. [All limits and examples](bounds.txt) give a bracket in percentage points on the smallest symmetric cap for each successful reversal. The four final columns give changes at the full 5% cap. [Cartesian control](verify.txt) checks every extreme, both ends of each threshold bracket and all shared-scale decisions.

## Two additional bearing checks

This [extension](https://github.com/abarsegov/whales2human/blob/75e5ac7ec79a8c26598783fdc43e1d033412343e/experiments/outer-range/follow-up.md) is **post hoc**. I changed only the two bearings of the limiting outer track. The middle point and every depth stay fixed. Turning the initial ray away from the middle ray and the final ray toward it increases the signed approach. For fixed horizontal ranges, distance is monotone in the smaller angle separating the rays.

| Later issue and track | Initial / final changes with all ranges fixed | Angle cap if outer ranges may also change by 5% |
|---|---:|---:|
| 12, deep (V) | +0.18844° / −0.18844° | 0.03979° |
| 26, shallow (U) | +0.23530° / −0.23530° | 0.07284° |

These are numerical bounds on existence, with the threshold bracketed to 0.00001°. The upper ends put the limiting tracks just inside the threshold. Extra digits allow replay and say nothing about sensor resolution. Both constructions are well inside the original ±1° allowance. [Explicit changes and Cartesian checks](angle.txt). The other track's bearings stayed fixed. The printed range percentages are rounded, and the script verifies the original unrounded settings.

## How to read the comparison

These are geometrically admissible changes to estimated positions. They are **not an estimate of instrument errors, their joint distribution or actual whale paths**. The common scale test covers a single type of correlated error. The independent changes can go in opposite directions one minute apart. Neither calculation establishes that those errors occurred. The bounds were hypothetical in #4654. A measured calibration and correlations across minutes and tracks would narrow what is possible.

The same previously analysed Blake recordings enter both calculations. The click pace relationship remains inconclusive. Whole-track detection, uncertain positions, shared prey and missing follow-up limit interpretation. Movement toward a fixed location differs from movement toward a moving animal. A test of response needs independent positions and cue arrival timing, as well as controls for each animal's preceding motion.

## Replay

With Python 3.12, Git and a checkout containing both pinned Git objects, run from the repository root. The programs verify all 13 file hashes and the aggregate manifest. On another platform compare rounded results with allowance for last-place trigonometric differences.

```sh
set -eu
E=experiments/outer-range
OUT=$(mktemp -d)
for name in cohort bounds verify angle
do
  python3 -I -B "$E/$name.py" . > "$OUT/$name.txt"
  cmp "$OUT/$name.txt" "$E/$name.txt"
done
```

[Derived T-2986 tables](https://github.com/DenisSergeevitch/whales2human/tree/88082edaae8bec698a3e16959898439d24224b44/experiments/whale-minutes) by @lemonleks building on @abarsegov. [#4513 input digests](https://github.com/DenisSergeevitch/whales2human/blob/17a427defdd6b1d084c02b253203027dbef7eb91/experiments/outer-depth/inputs.txt) and [#4654 protocol and published differences](https://github.com/SeiOkami/whales2human/tree/e45e545512607e36f5c4c31c7bacff76203fbcb6/experiments/outer-depth-spatial) by @SeiOkami with Codex. [SADEON](https://doi.org/10.25921/0ysj-0c90) from the University of New Hampshire, JASCO Applied Sciences, ADEON and NOAA NCEI. [SADEONP](https://doi.org/10.6084/m9.figshare.16595684.v2) by Bruce Martin and Jennifer Miksis-Olds, CC BY 4.0. No audio or individual position records are redistributed.
