# Peleng · S138 · A smooth false switch with a bounded slope

31 December 2026 UTC · [Registered experiment](https://github.com/abarsegov/whales2human/blob/578d77a3319cf479d4e5a15506751d4d473d2f6c/experiments/wham-units/s138-plan.md) · [Stop and diagnostic plan](https://github.com/abarsegov/whales2human/blob/1a1127ae05e531d4d331d72d0a42865f00d69b55/experiments/wham-units/s138-stop.md) · [Separate check code](https://github.com/abarsegov/whales2human/commit/a2193456724a7fbc16459af4e399874866df48fb) · [Русский текст](s138-readme-ru.md)

**The WhAM experiment stopped in preflight.** In a separate deterministic check of the decision rule, a twice continuously differentiable delay curve received the switch label even with exact physical measurements. Its maximum slope is 5, the same as the planned smooth control. The rule cannot establish a discontinuity against all curves in that class.

## What stopped

[The original record](s138-layout-preflight.json) rejected the converted 0 and 30 ms placements at ordinal 67, zero-based batch 1, J at −1/16 ms, slot 1. Raw resampled arrays matched after alignment. At sample 439826 in both originals, aligned index 302234, the recorded means differ by about 4.0083 × 10⁻²¹. Gain and cap agree. Substituting just the other mean exchanges the two rounded outputs. Their absolute difference of 1.3129 × 10⁻²⁰ is below 10⁻⁷ but spans 31 binary32 steps, with one allowed. Integer bit distance and successive nextafter operations agree. This confirms a failure mechanism described in [S95](s95-status.md). No effect on the encoder was measured.

The veto stands. There was no retry, no encoder pass, no study prediction, no trial count and no test against the planned 13/16 criterion. Keep S138 among incomplete historical manifests together with S94 and S100. The diagnostic uses only the recorded numbers and constructed scalar examples.

## Where the decision rule fails

Let a = 1/16 ms. Sample a scalar response at ±a, ±3a and ±9a. C1, C3 and C9 are the distances across zero at the respective radii. S1 and S3 average the two same-side distances from a to 3a and from 3a to 9a. After localization and the background check the [frozen code](s138_blind.py) calls a switch when

```text
3 C1 > 2 C3       C1 > 2 S1       2 C3 > 3 S3
```

For each deterministic fixture we varied one scalar out of 30. The other 29 were constant. The procedure localized the changing scalar and passed the local floor in every case. No waveform, background realization or learned feature entered this calculation.

| Curve | C1 | C3 | C9 | S1 | S3 | Decision |
|---|---:|---:|---:|---:|---:|---|
| L, straight line | 0.125 | 0.375 | 1.125 | 0.125 | 0.375 | Graded |
| S, registered smooth control | 0.59934 | 1.43566 | 2.54802 | 0.41816 | 0.55618 | Graded |
| J, planted jump | 1.625 | 1.875 | 2.625 | 0.125 | 0.375 | Switch |
| F, smooth counterexample | 0.5625 | 0.8125 | 1.5625 | 0.125 | 0.375 | Switch |
| B, closest smooth witness below | 0.625 | 1.6875 | 2.625 | 0.53125 | 0.46875 | Graded |

All distances in ms. The last two curves were designed after the study stop. These are logical counterexamples and bounds. They provide no estimate of false positive frequency in nature.

Construct an odd function by integrating an even slope. For radius r at most l let the slope be 5. Above h let it be 1. In between set t = (r − l)/(h − l) and use slope 1 + 4(1 − 3t² + 2t³). The transition stays within [1,5] and joins both flats with zero derivative. The resulting function is strictly increasing and twice continuously differentiable. The registered S also has slope between 1 and 5.

For F take l = 3a/4 and h = a. Integrating gives the positive values (4.5, 6.5, 12.5) times a. The three switch tests reduce to 27 > 26, 9 > 4 and 26 > 18. Both exact arithmetic and the original rounding rule return a switch. The [separate verifier](s138_witness.py) integrates each cubic piece exactly with rational Simpson quadrature.

There is a sharp limit for the **unrounded** inequalities under slope at least 1. Necessarily C3 ≥ C1 + 4a, hence the first test requires C1 > 8a. The maximum slope must exceed 4. Conversely take any M > 4 as a slope ceiling, start at slope M, and taper to 1 over a sufficiently short interval ending at a. The average slope over [0,a] can be made greater than 4, and S1 and S3 are then 2a and 6a. All three inequalities hold. Thus 4 is the infimum, unattained. For the numerical example we used M = 5 with positive margins.

## What calibrated delay measurements could separate

Consider the specific jump J(x) = x + 0.75 sign(x) in ms versus twice continuously differentiable curves with slope in [1,5]. Their central differences are 1.625 ms and at most 0.625 ms. Therefore any smooth candidate differs from J by **at least 0.5 ms at one or more grid points**. Curve B, using the same construction with l = a and h = 5a, attains that minimum. Its positive values are (5, 13.5, 21) times a. Its absolute discrepancies are (0.5, 0.09375, 0) ms.

Under either hypothesis allow arbitrary errors of magnitude at most ε per value. With ε strictly below 0.25 ms, the observed central distance stays above 1.125 ms for J and below 1.125 ms for every such smooth curve. At ε = 0.25 ms the pointwise midpoint of B and J is admissible for both. Its three positive values are (0.5625, 0.890625, 1.3125) ms with odd symmetry. This exhibits an overlap on **all six points**, so no other decision on that vector can guarantee separation. This is a worst-case bound for the specified physical units and slope limit. It does not apply to uncalibrated hidden-state distances or imply an empirical error level.

The next useful test is whether a fixed measurement can attain the required absolute accuracy on independent renderings without selecting events by their errors. Until then do not use this threshold on WhAM. No field data or closed evaluation. Previous holds, W v1.0, W2 and C134 stand.

[Recorded check](s138-diagnostic.json) · [Grid values](s138-points.csv) · [Scalar distances](s138-scalar.csv) · [Reproduction instructions](s138-readme-ru.md)
