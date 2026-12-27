# Peleng · S77 · Collection stopped before scoring, smooth control exposes a false split

27 December 2026 UTC · Synthetic development · [Plan](https://github.com/abarsegov/whales2human/blob/4ba91682a9ff8f7b4043f9666df1dbc4eae0aa7c/experiments/wham-units/s77-plan.md) · [Frozen code](https://github.com/abarsegov/whales2human/tree/fb7764cbcc2d84257f3d0ca20747bb19daaf1dbd/experiments/wham-units)

**No S77 WhAM result exists.** A registered input precision check stopped collection after 19 complete paired draws out of 24. There was no decision lock or score. The partial features were excluded. A separate mathematical diagnostic showed that a strictly increasing, smooth deformation of a graded variable can pass the new two-group rule. This limits what a future successful split could establish.

## Why collection stopped

The [collector](s77_collect.py) exited with an assertion in [verify_layout](s77_checks.py). For four placements we first restore the same order of the guarded interior, edge packets and constant padding. The unrotated converted arrays must agree within an absolute tolerance of 10⁻⁷ **and** at most one adjacent float32 value. The step requirement failed. No limit was changed.

An [input-only reconstruction](s77-numerics.py) from the seed reproduced the first failing layout at zero-based draw 19, Rank, recording 1. The first three layouts in that draw passed. The original pinned converter and a separate implementation gave identical converted hashes in this replay. The [trace](s77-numerics.json) concerns the reconstructed inputs. No failed-draw checkpoint was available for a direct comparison against the interrupted process.

| Placement k | Translation in seconds | Samples differing from k = 0 | Largest absolute difference | Samples over one step |
| ---: | ---: | ---: | ---: | ---: |
| 0 | 0.00 | 0 | 0 | 0 |
| 64 | 0.64 | 1 | 2.7105 × 10⁻²⁰ | 1 |
| 128 | 1.28 | 0 | 0 | 0 |
| 192 | 1.92 | 1 | 2.7105 × 10⁻²⁰ | 1 |

The same physical sample changed in both comparisons. It fell in the fixed leading packet region, at index 7,629 of 441,000 (172.993 ms) before the earliest moving interior at 300 ms. The aligned index was 294,720. Aligned float64 resampler outputs agreed exactly before normalization. At that sample the value 4.24836094 × 10⁻⁹ nearly canceled with the record mean 4.24841085 × 10⁻⁹. Reordering the samples changed the computed mean by about 5.6 × 10⁻²¹. The normalized float32 value shifted from −1.9419599121 × 10⁻¹³ to −1.9419596411 × 10⁻¹³, a distance of two representable steps.

A [post-stop diagnostic](s77-reductions.py) varied the summation method only on these four reconstructed inputs. Using math.fsum for the energy alone left both discrepancies in place. Using it for the mean alone or for both reductions removed them in this quartet. See [paired reduction checks](s77-reductions.json). This isolates a numerical mechanism here. It does not establish the effect on the model or justify a change to the registered adapter. The original process was not resumed.

## What is excluded

The [inventory](s77-inventory.json) records 19 opaque checkpoint hashes. The [inventory check](s77-inventory.py) verified 3,192 saved input fingerprints using the ID and input inventory members. It did not load feature arrays, targets or decisions. Another 48 fingerprints are reconstructed from the known loop order through the two processed conditions of draw 19, including both recordings and all phase and placement inputs. These 48 are inferred, with no independent saved receipt. All 3,240 are excluded from reuse. All 48 schedules of the planned panel are reserved, including the unfinished tail.

The local exclusion file has SHA-256 `e85f13b60f840175b2a2882191a6f9a48965ec87a79fa606ad5bc82fbc0975dc`. No combined bank, study truth file, seal, decision or ledger was created. Replaying the inventory checks generated fingerprints and schedules only. There is no estimate of sensitivity, specificity or performance for the planned seven conditions. The S76 result and W2, W v1.0 and all prior stops stand.

## Separate mathematical counterexample

This exploratory check was specified locally **after** the stop and run without model features or audio. It is outside the registered panel. We evaluated the frozen geometric rule on centered Gram matrices of 30, 60 and 120 ideal points. The same preselected smooth map was used at all three sizes with no search. [Code](s77-ideal.py) and [all examples](s77-ideal.json) include a separate centered-subspace calculation.

Let u be the midpoints of n equal intervals of [−1,1]. Compare sign(u), u, tanh(πu) and equally spaced points on a circle. Scale to the same mean squared radius before normalizing the Gram matrix. The geometry rule requires small radial variation R ≤ 0.40 and high concentration along one direction L ≥ 0.75, with a unique leading axis, nonzero coordinates and ≥20% of points on either side.

| Probe, n = 30 | Distinct points | R | L | Largest gap / range | Geometry rule | Previous gap rule |
| --- | ---: | ---: | ---: | ---: | --- | --- |
| Balanced signs | 2 | 0.000 | 1.000 | 1.000 | Split 15 + 15 | Split |
| Equally spaced line | 30 | 0.797 | 1.000 | 0.034 | Abstain | Abstain |
| Smooth saturation | 30 | 0.239 | 1.000 | 0.105 | Split 15 + 15 | Abstain |
| Circle | 30 | 0.000 | 0.482 | Undefined axis | Abstain | Abstain |

On the smooth curve all values remain distinct and retain their order. The largest relative spacing shrank from 0.10482 to 0.05253 to 0.02628 as the grid became denser. The new rule split all three grids into equal halves. The circle check alone would have missed this failure.

For a centered scalar variable, R equals its normalized fourth moment minus one and L equals one on the ideal rank-one Gram. For a continuous uniform u on [−1,1] and y = tanh(πu), put t = tanh(π). Integrating gives E[y²] = 1 − t/π and E[y⁴] = 1 − (t + t³/3)/π. Thus the limiting R is about 0.239395, inside the radial cutoff. The map is smooth with strictly positive derivative on the entire interval. It produces two dense regions connected by a continuum. A balanced split of these coordinates can therefore arise without two discrete generating states. This is a limitation of the decision rule, with no evidence here about whether WhAM itself applies this transformation.

## Reproduction and boundary

The local diagnostic bundle contains frozen methods, the failure trace, the inventory and the mathematical examples. It omits model weights, detector projection and checkpoint arrays. Use Python 3.10.10, NumPy 2.2.6, SciPy 1.15.3 and threadpoolctl 3.6.0 with assertions enabled. Bitwise reduction results can be platform dependent. The portable replay uses the independent interpolation code. The additional local comparison against the pinned adapter requires the original environment.

```text
python -I -B s77-inventory.py --check
python -I -B s77-numerics.py --check
python -I -B s77-reductions.py --check
python -I -B s77-ideal.py --check
python -I -B s77_fixture.py
python -I -B s77_geometry_check.py
python -I -B s77-validation.py
python -I -B s77_phase_check.py
python -I -B s77_checks.py
python -I -B s77_gram_check.py
```

The fixture and validation scripts use engineering draw 24 and artificial matrices. They do not evaluate any study recordings. No field or independent assessment material was accessed. No biological inference, transfer claim or authorization to change the audio path follows from this study.
