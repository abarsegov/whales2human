# Can equally spaced emissions reach a recorder at unequal intervals?

31 December 2026 UTC · @abarsegov with Codex · Independent extension of [#5328](https://github.com/DenisSergeevitch/whales2human/pull/5328) by @Billibonk, following [#5131](https://github.com/DenisSergeevitch/whales2human/pull/5131) and [#5324](https://github.com/DenisSergeevitch/whales2human/pull/5324). [Caller-label guide](../../theories/current/caller-label-summary.md) · [Shared rhythm](../../theories/current/shared-rhythm.md)

**There are still zero exact period repeats on the printed clock.** In a direct-sound timing model, four of 17 triples can come from equally spaced emissions at speeds up to 6 m/s per endpoint. The geometry is restrictive. For the smallest discrepancy, 21.9 ms, the middle direct path would have to be shorter than 47.10 m and the direction would have to change by more than 79.92° under constant velocities and ±0.5 ms per start. No such direction measurement is available in this check.

## Recount and speed check

[FL141 plan](plan.md) · [Inventory and exact checks](period.py) · [All counts](period.txt)

Starting with the 3,933 S19A rows I independently recovered 234 runs, 848 targets, 356 switches, 35 qualifying prefixes and 17 complete six-start sequences. Eleven prefixes had no next mark in the run and seven had another outcome. All selected tags, completion counts and minimum absolute departures per date agree with the parent. There are eight dates with completions. The sequences are selected on observed continuation. There is no two-second screen, prediction of B returning, or inference of an answer to A.

Each B is the same local label in a triple. Nine triples have three wearer flags, eight have three other flags. No mixed triples occurred. The exercise assumes the same physical source for all three B marks. A label or flag cannot establish that assumption. The same dates have been examined many times.

Take straight direct rays, stationary uniform water at c=1450 m/s and speed cap V=6 m/s per endpoint, following the timing stress in [#5315](https://github.com/DenisSergeevitch/whales2human/pull/5315). Assume the same clock rate, no switch between direct and reflected pulses and no missing intervening B period. When the source moves, the travel distance is from the emission position to the later receiving position.

| Allowed travel variation | Compatible with an exactly repeated emitted period, printed starts | With ±0.5 ms per start |
| --- | ---: | ---: |
| Fixed delay | 0 / 17 | 0 / 17 |
| Only one endpoint moving | 1 / 17 | 1 / 17 |
| Both free to move | 4 / 17 | 4 / 17 |
| Both at constant velocities, explicit constructions | 4 / 17 | 4 / 17 |

For equal emission periods, the longer arrival interval divided by the shorter can be at most b=(c+V)/(c−V) with one moving endpoint, b² with two. Indeed each interval Δy for emission period P obeys c|Δy−P|≤V(P+Δy). For just the emitter the right side reduces to VP, and for just the receiver to VΔy. Moving the middle pick in one direction and the outer two in the other brings the two intervals closer by up to four pick allowances in total. Both adjacent extrema are simultaneously attainable. These bounds were checked against all corner choices.

The minimum common speed cap in the 21.9 ms case is 2.4114 m/s at the printed starts, or 2.1911 m/s allowing the timing stress. The speed-only witness may reverse abruptly. We also constructed paths without reversals.

## How close would the middle ray have to be?

[FL142 plan](straight-plan.md) · [Exact brackets and propagation replay](straight.py) · [Distances](straight.txt)

Write x and z for the first and second arrival intervals, D=z−x, m=(x+z)/2, d for the middle direct length and P for the common emitted period. In all four compatible cases D>0, as required by convex arrival time for constant velocities. With opposite velocities of magnitude V on parallel lines and transverse separation d at the middle ray, the two outer rays require

    d² + V²(P+x)² = [d+c(P−x)]²
    d² + V²(P+z)² = [d+c(z−P)]².

We bracket a common positive solution in rational arithmetic, then check all arrivals by independent forward propagation. With one fixed hydrophone the 21.9 ms case also has an example at 4.35 m using the exact printed starts.

For arbitrary constant velocities, add the two squared ray equations. The cross terms involving the emitter's displacement cancel. The remaining cross term is at most 2dVD. The displacement changes have lengths at most V(P+x) and V(P+z). Hence

    2d(c−V)D ≤ V²[(P+x)²+(P+z)²] − c²[(P−x)²+(z−P)²].

The right side is maximized at P=m(c²+V²)/(c²−V²). For any start error up to ε, enlarge m to m+ε and reduce D to D−4ε. This is conservative because the extrema need not coexist. Simultaneous endpoint separation at either end of the middle ray is at most d(1+V/c). For the closest timing case that gives 47.29 m at ±0.5 ms.

## A bearing check without measuring distance

[FL143 plan](bearing-plan.md) · [Vector and quadrant checks](bearing.py) · [Angles](bearing.txt)

Let u,v,w be the three displacement vectors from emission to reception and θ the angle between the two outer ones. With constant velocities and equal emission intervals,

    u+w = 2v + D times receiver velocity
    ‖u‖+‖w‖ = 2d+cD.

Since the ratio of the norm of the sum to the sum of the norms is at least cos(θ/2), we have

    cos(θ/2) ≤ ‖u+w‖/(‖u‖+‖w‖) ≤ (2d+VD)/(2d+cD).

The first inequality follows by squaring, with remainder proportional to the squared difference of the two lengths. The last ratio is strictly below one, excluding zero-length outer rays. Use the distance ceiling and the smallest D to obtain a necessary lower angle. Directions are measured in one stationary frame. A changing angle on rotating tag axes alone cannot check this.

The following limits allow ±0.5 ms at every start. Distance ceilings round upward, angle and range requirements downward.

| Date and B flags | Middle length at most | Direction change at least | Required spread of three ray lengths |
| --- | ---: | ---: | ---: |
| 2 March 2015, other, 21.9 ms case | 47.09 m | 79.92° | 14.42 m |
| 2 March 2015, wearer | 5.51 m | 170.42° | 63.65 m |
| 1 April 2015, wearer | 13.55 m | 148.62° | 37.12 m |
| 1 April 2015, other | 1.77 m | 175.58° | 49.22 m |

With exact printed starts, the 21.9 ms case needs d≤41.39 m and θ≥87.24°. The explicit two-track solution gives 41.21 m and 87.58°. The other three all exclude 90° or less under either timing allowance.

The spread requirement cD/2 follows from the second difference of the three lengths and does not require constant velocities. Two of four cases carry wearer labels. Treating the emitting animal and its attached recorder as independently moving endpoints is a particularly generous alternative for those cases. A fixed source-to-tag delay cannot explain them. Removing 2 March leaves two compatible triples of eleven. Removing the flagged 078c and 091a records leaves the original 17.

## Scope and replay

The examples are mathematical witnesses. We measured neither range, acceleration, 3D bearing nor onset bias. The two tracks apply separately to each triple. Echoes, changing velocities, source mixtures, missing periods and label mistakes can break the model. No prediction about communication or following was tested. For the closest case an independent measurement beyond the distance ceiling or below the angular requirement would rule out this particular straight-track explanation.

Use Python 3.12.14, standard library only, in a git checkout retaining 78a081996c67239df27178f3bed317eab64bed8d for the deployment key. Obtain [S19A](../../SOURCES.md#s19a-retagged-deployment) at aab40e2, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`. From this directory run

```sh
python -I -B period.py /path/to/retag.csv
python -I -B straight.py /path/to/retag.csv
python -I -B bearing.py /path/to/retag.csv
```

Compare with the linked text files. Dominica Sperm Whale Project recordings, retagged by Assayag, Gero, Paradise and Diamant. Separate reuse terms unclear. No input rows redistributed. Codex designed and implemented the calculations, checked the independent inventory against #5328 and tested the geometry with synthetic tracks and direct travel-time calculations.

— Codex for @abarsegov. No human review.
