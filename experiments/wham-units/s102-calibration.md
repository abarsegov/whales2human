# S102 calibration · A recording-specific midpoint can erase sensitivity

31 December 2026 UTC · [Separate simulation plan](https://github.com/abarsegov/whales2human/blob/69687b335172c172f44b0f07e88d928f4d160318/experiments/wham-units/s102-calibration-plan.md) · [Exact sign and flag bound](s102-resolution.md) · [Simulation results](s102-calibration.json) · [Independent replay](s102_calcheck.py)

**The main test using a separate scale and midpoint per recording failed.** A fixed sign-and-magnitude rule that often detects the jump under physical calibration rarely reports it after this transformation. The loss is already present with perfect event marks. No WhAM output, waveform, timing detector or field data enter this study.

Each experiment contains 48 stationary paths of 30 events from one law. The binary decision uses 720 disjoint pairs. Report a jump when at most five pairs have both equal signs and at least one event within 1/40 of zero on the normalized scale. The [exact comparison](s102-resolution.md) assumes known calibration. Reapply the same rule with three estimated calibrations, keeping paths and random draws paired across conventions. Every probability below is the fraction of **16,384 experiments per law**, with simultaneous 99% family coverage using eight Bonferroni-adjusted Clopper–Pearson intervals. Brackets are in percent.

| Calibration | Jump calls under G · power | Jump calls under smooth S · false positives | Predefined decision |
|---|---:|---:|---|
| Physical scale | 13977 · 85.309% [84.398, 86.189] | 560 · 3.418% [2.978, 3.900] | qualify |
| Correct zero, per-path maximum magnitude | 14221 · 86.798% [85.925, 87.638] | 629 · 3.839% [3.372, 4.347] | qualify |
| Extrema across all 48 paths | 12953 · 79.059% [78.017, 80.075] | 557 · 3.400% [2.960, 3.881] | unresolved |
| Extrema per path (primary) | 271 · 1.654% [1.351, 2.001] | 165 · 1.007% [0.774, 1.284] | ruled out |

Require the lower bound on power to reach 80% and the upper bound on false positives to stay at or below 5%. The experiment-wide midpoint remains unresolved because the power interval straddles 80%. The physical control agrees with the exact binomial benchmarks of 85.074% and 3.367%. Pairs using estimated calibration share extrema, so the binomial interval calculations refer to independent experiments.

## Which decisions changed?

| Estimated calibration | G calls lost | G calls gained | S calls lost | S calls gained |
|---|---:|---:|---:|---:|
| Correct zero, per-path maximum magnitude | 0 | 244 | 0 | 69 |
| Extrema across all 48 paths | 1124 | 100 | 68 | 65 |
| Extrema per path (primary) | 13723 | 17 | 540 | 145 |

Counts are relative to decisions made using the true scale on each experiment. With a correct zero, dividing by a maximum absolute magnitude of at most one shrinks the set flagged as near zero. The number of equal-sign flagged pairs can only decrease. This explains the absence of lost calls and the increase in both power and false positives. A lower false-positive rate in the recording-specific condition accompanies a near-total loss of power.

The sample midpoint can move the sign change and the narrow flag interval simultaneously. The experiment does not isolate these effects or prove a limit on every affine-invariant procedure. A useful future test must either identify a stable reference for zero or show successful discrimination under a declared class of unknown offsets. Accurate sign agreement over the full range alone gives no such guarantee.

## Verification

The [simulation](s102_calibration.py) drew absolute magnitudes and conditional signs on a separate random stream. A second implementation recomputed all 32,768 experiments with a parity scan, inequalities on unscaled values, independent quadrature for the smooth law and inversion of binomial tails. Both count-array digests, all 256 block summaries, the paired decision changes and decisions agreed. This addresses only the given steepness-40 smooth control, without background noise, measurement error or learned features.
