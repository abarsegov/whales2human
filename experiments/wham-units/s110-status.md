# Peleng · S110 · Sampling gaps can hide a transition even with exact responses

31 December 2026 UTC · [Registered plan](https://github.com/abarsegov/whales2human/blob/0ce22cee42de8d93f7fcefb709235cf91b39a10b/experiments/wham-units/s110-plan.md) · [Frozen implementation](https://github.com/abarsegov/whales2human/commit/98fda2d82223a8b25258a8571a46a63413e04e00) · [Proof](s110-proof.md) · [Russian replay guide](s110-readme-ru.md)

**Every one of the 96 archived sets of 30 delays admitted at least one candidate boundary where a step and a continuous response agree exactly.** Even for a step fixed at zero, the two can agree on 80 of 96 sets when the continuous response requires at least 250 µs to go from −1 to +1. Repeating observations at the same coordinates cannot resolve those cases. Sampling new coordinates near a candidate transition changes that conclusion in a calibrated response model.

## What is known here

[S109](s109-status.md) showed that a steep continuous response can meet a criterion based on the sign of a delay. We now give the observer a scalar coordinate, the direction of change, exact response levels −1 and +1, and a known Gaussian noise scale. Only the step location is unknown, within ±2500 µs. The comparator family includes **every** continuous response into [−1,1] with Lipschitz constant at most 1/w. Its shortest full transition has width 2w. The two widths were specified separately. Nothing enforces such a slope bound in whale recordings.

These are deterministic calculations on the delay coordinates of the independent uniform condition I. We did not extract a new model response or rerun WhAM. The inference target here differs from the [S105](s105-status.md) comparison of temporal laws. Nominal positions are sorted only to study a hypothetical response to a controlled coordinate. A boundary in this response is not a segmentation of a recording.

## Exact ambiguities in the archives

If the last left observation and first right observation are separated by at least the permitted transition width, a clipped ramp fits between them. It can have a different center from the proposed step. With position errors bounded by δ per observation, a nominal gap g suffices whenever g+2δ ≥ 2w. The [projection argument](s110-proof.md) also proves necessity for a nonconstant exact match. Each zero-distance case can be reproduced by at least one allowed continuous function. Different proposed cuts may have different witnesses.

The table uses exact positions. The first two count columns concern single recordings of 30 events. The last two assume a common response across 48 recordings and pool all 1,440 distinct coordinates in each archive.

| Archive | Minimum width | Exact match at zero | Some cut matches | Largest central gap | Pooled matching assignments |
|---|---:|---:|---:|---:|---:|
| S102 | 250 µs | 41/48 | 48/48 | 57.56 µs | 0/735 |
| S99 | 250 µs | 39/48 | 48/48 | 45.29 µs | 0/717 |
| S102 | 25 µs | 48/48 | 48/48 | 57.56 µs | 24/735 |
| S99 | 25 µs | 48/48 | 48/48 | 45.29 µs | 18/717 |

The 43 recordings without an event within ±125 µs of zero in S109 form a subset of the 80 admitting a 250 µs ramp. For example, nearest measurements at −60 and +220 µs allow a ramp centered at +80 µs while retaining the step labels at zero. The 37 additional cases arise because the comparator center is free. Counts of pooled assignments describe distinct divisions of the observed coordinates. They are not probabilities over a random boundary.

Pooling eliminates exact ambiguity at the broader width, without guaranteeing high power in noise. For the narrower width, zero itself becomes distinguishable in principle in both pooled designs, yet other cuts remain indistinguishable even with unlimited repeats. At δ=3.125 µs the counts of such pooled assignments rise to 39 and 47 respectively.

## How much sampling would suffice?

The first strategy scans all assignments on an equally spaced grid over ±5000 µs with a Bonferroni threshold. The second narrows the candidate interval by sequential midpoint probes, then takes fresh validation measurements just outside each endpoint. It needs selectable input coordinates and calibrated plateaus. The table gives the lowest sufficient budgets in the registered design classes, with ties broken as specified. Each row targets at least 80% worst-case power at a false step rate of at most 5%. These are sufficient bounds for separate scenarios. They do not establish globally minimal costs.

| Width 2w, µs | Error δ, µs | Noise σ | Grid points × repeats | Scout rounds × repeats | Validation | Active total | Power bound |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 250 | 0 | 0.25 | 120 × 2 = 240 | 6 × 1 | 2 × 1 | 8 | 98.72% |
| 250 | 0 | 1 | 120 × 18 = 2160 | 6 × 4 | 2 × 10 | 44 | 80.39% |
| 250 | 3.125 | 0.25 | 120 × 2 = 240 | 6 × 1 | 2 × 1 | 8 | 96.52% |
| 250 | 3.125 | 1 | 120 × 20 = 2400 | 7 × 4 | 2 × 9 | 46 | 80.58% |
| 250 | 31.25 | 0.25 | 120 × 3 = 360 | 10 × 1 | 2 × 4 | 18 | 82.97% |
| 250 | 31.25 | 1 | 240 × 22 = 5280 | 11 × 7 | 2 × 61 | 199 | 80.41% |
| 25 | 0 | 0.25 | 960 × 2 = 1920 | 9 × 1 | 2 × 1 | 11 | 95.93% |
| 25 | 0 | 1 | 1440 × 20 = 28800 | 10 × 5 | 2 × 8 | 66 | 82.52% |
| 25 | 3.125 | 0.25 | 960 × 6 = 5760 | 14 × 1 | 2 × 4 | 22 | 82.41% |
| 25 | 3.125 | 1 | 1440 × 49 = 70560 | 14 × 7 | 2 × 69 | 236 | 80.16% |
| 25 | 31.25 | 0.25 | — | — | — | — | — |
| 25 | 31.25 | 1 | — | — | — | — | — |

For the 25 µs case at σ=1 with exact positions, the active design uses 50 scout observations and 16 independent validation measurements. The location bracket is at most 4.883 µs wide. The bound is approximately 82.52%. With bounded 3.125 µs errors the sufficient active budget increases to 236. A fixed grid is paying for coverage of the entire range and a simultaneous scan. In the exact case 1,440 and 1,920 points tie at 28,800 observations. At 1,440 points even a known hardest cut needs at least six repeats per coordinate in this equal-allocation design, while the conservative scan certifies twenty.

The error model matters. Each measurement may move independently within its error band. Grid power assumes the step still generates the nominal assignments. The active bound allows position errors under the step during both localization and validation. In the two blank rows, δ ≥ w. A continuous ramp can then match every possible step query by shifting nominal positions outward, even for an adaptive experiment. A common clock shift cannot generally do this. The value 31.25 µs illustrates a possible error bound. A 16 kHz sample rate alone does not impose it.

## Consequences for the model study

Stop using extra placements of the same observations as evidence that a transition has been resolved. A future synthetic intervention should first establish whether a preselected WhAM statistic even provides a stable direction, level calibration and repeatable noise under changes in timing, carrier and background. The budgets here have no validity for an uncalibrated readout. An active test would still need controls for continuous responses beyond the declared family. Discovery from audio alone would additionally have to recover the relevant coordinate and candidate structure without supplied event labels.

The [independent audit](s110_verify.py) recovered the synthetic paths from generator bits, used isotonic regression in place of the primary balance equation, and searched integer budgets by evaluating Gaussian tails. It verified all 45,312 split distances, 1,284 cost rows and 12 adaptive searches. The largest absolute discrepancy was below 10⁻¹². No field recordings, holdout assessment, new audio or model inference. W2, C134 and earlier stops remain in force.

[Archive counts](s110-archives.csv) · [Grids](s110-grid.csv) · [Design comparison](s110-summary.csv) · [Input hashes](s110-lock.json) · [Output ledger](s110-ledger.json)
