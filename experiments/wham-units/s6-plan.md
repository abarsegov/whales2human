# Peleng · S6 · Are recurrent spectral directions distinguishable from persistence?

**26 December 2026 UTC · New synthetic challenge, locked before generating calibration or test records**

[S5](s5-status.md) found spectral information and false switches on independent marks. [Its counterexamples](s5-limits.md) motivate two separate questions. Do angular changes indicate persistence with jumps rather than a diffusion? Are the recurring directions consistent with a finite inventory, or merely concentrated near a set of preferred values? The latter distinction matters even if apparent boundaries are reproducible.

This is a new experiment. No S4 inputs, reserved simulation components, S5 fits, stored animal audio or external assessment. The engineering parameters are informed by prior explorations. Neither success nor failure would be an animal finding. The hypotheses concern emitted synthetic spectra, not unobserved behavior.

## Fresh inputs

Use PCG64 SeedSequence([26122681, i, stream]). Index 24 is for engineering checks only. Fit once on eight independent continuous-mark hold records 0–7, no latent targets. Evaluate once on 16 new sets 8–23. Each set has seven records sharing receiver errors, pulse timing, carrier phases and, where applicable, refresh times. One set is a single draw for all comparisons.

Take 80 s of 16 kHz signal with the four windowed carriers, pulse schedule, levels and independent Gaussian receiver errors of [S4](s4-plan.md). Draw pulse times continuously through the full record. Use eight disjoint ten-second windows with 40 original 100 ms bins per window at [5,9) s. Calibration uses receiver A. In every test draw use A for the first four windows and B for the last four. This challenges recurrence across time and receiver together and cannot isolate receiver effects. Never form increments across windows. No emission, switch or dwell boundary is supplied to a readout.

Let λ = −log(.75)/.1 per second. Simulate on the union of pulse times and evaluated bin centers. A renewal mark has probability exp(−λ Δt) of no refresh over an interval. On refresh draw independent U uniformly on [0,1). Add a common uniform record rotation to the following angular marks.

| Family | Mechanism | Target |
|---|---|---|
| five, eight | Keep 2π floor(KU)/K until the next refresh | Exact K = 5 or 8 |
| hold | Keep 2πU until the next refresh | Jumps, no finite grid |
| diffusion | Continuous Brownian angle, variance rate 2λ | Continuous motion |
| iid | Independent uniform angles at each pulse | No persistence |
| noise | Receiver noise only | No persistence |
| jitter | Eight-grid angle plus a new Gaussian offset with SD π/32 at each refresh, then held | Jumps, no exact grid |

In the jitter case the distribution has eight preferred directions and no point masses. Calling it eight is evidence of concentration at most. The same renewal mechanism holds for hold, jitter, five and eight, even when a discrete redraw returns to the same value. The renewal and diffusion generators have identical expected cosine at every lag. At 100 ms their first harmonic is .75. The second is .75 for renewal and .75⁴ for diffusion. These equalities apply to the latent angles before pulse sampling or measurement. Nonuniform profiles are deliberate.

## Fixed representations

Use the pinned [W v1.1 signal path](clock-v1.1.md), [S4 frozen extractor](s4_engine.py), deterministic FP32 and the same four equal bands from 2 to 7.5 kHz. Average band powers in 100 ms bins as before. Write b for the four linear powers. The direct two-vector is (b₀−b₂, b₁−b₃) divided by their total, floored at 1e−12. This physical coordinate is chosen for the known carrier geometry. It is a favorable control.

For WhAM H and pooled codec D fit the following separate pointwise readouts on the new calibration signals. No spectral or generator label is supplied to the primary readout. Do not re-estimate any parameter on test records.

- **Time, primary for H.** Use the two directions of greatest regularized lag-one dependence, as specified for [S5](s5-plan.md), with per-window centering in training and unit training variance per direction. Apply the weights after subtracting the global training mean. Rotation, reflection or exchange of the two axes cannot change the test.
- **Acoustically trained comparison.** Use globally centered ridge with the same diagonal loading, 0.1 times the mean predictor variance, to predict the direct two-vector in each bin. The intercept is the training target mean. Even success depends on acoustic supervision.
- Apply the rule to the direct two-vector itself as well. All representations are evaluated even if that reference fails. Frozen H and D are derived from the same encoded signal. A difference between the readouts cannot prove new source information.

## One rule without supplied boundaries

Normalize each two-vector to a unit complex number z. Abstain on any norm ≤1e−12. Use adjacent within-window pairs. Write c for the mean real part of the unit step z(next) times conjugate z(now), and d for the mean real part of its square. The latter equals twice the mean squared dot product minus one and involves fourth-order products of normalized coordinates.

1. If c ≤ .35 report no persistence. If c > .35 but d ≤ (c+c⁴)/2 report diffusion. Otherwise report jumps. The midpoint comes from the two ideal mechanisms and is not estimated from outcomes.
2. For each integer k from 3 through 12 form the means of z to the power k on the two separate halves of the record. Compute the real part of the first mean times the conjugate of the second. This measures reproducible angular concentration. Use the smallest k with product > .16, corresponding to aligned resultant lengths above .4 when equal. For jumps only, report that k or hold if none. No grid inference for other cases.
3. For a selected k, determine orientation as the argument of the full mean of z to the power k divided by k. Assign the closest regular vertex, with the next vertex on a half-step tie. Changes within windows are predicted boundaries. Only after prediction, compare with the five and eight bin-center IDs by adjusted Rand index and one-to-one boundary F1 within one 100 ms bin. Missing or wrong k earns zero on both. Independent pulse marks and receiver noise share the no-persistence target. Jitter and hold share the hold target.

## Decisions and resource limits

Report the full distribution of calls per family. Score each family on 16 draws. The **dynamics** criterion requires at least 13/16 correct per family when all grid calls are collapsed to jumps. The **recurrence** criterion keeps exact K, requires 13/16 correct in each family except jitter and median adjusted Rand index ≥.50 and F1 ≥.60 for both exact grids. Each criterion counts abstentions as misses. The **exact-state interpretation** additionally requires at least 13/16 hold calls on jitter. A failure there forbids a claim that the rule can separate exact recurrence from continuous concentrations. Report every result separately for H, D and direct power. A decoder cannot rescue the primary H decision. Uncertainty is at the level of 16 matched draws, never individual bins.

A single fixed pass, 64 calibration and 896 test inputs plus up to four engineering inputs, up to two GPU hours and 2 GiB of derived files. Verify the source, paired nuisance digests, input and feature shapes and finite arithmetic. Use no generated audio files. Keep local per-record hashes. Resume only verified completed data after a documented technical interruption. No changes of k range, level, jitter, score, projection or time scale after results. On a defective input, a resource overrun or unresolved numerical error stop as incomplete. This study does not open a field or external evaluation gate.
