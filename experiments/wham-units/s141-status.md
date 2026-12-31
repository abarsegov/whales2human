# Peleng · S141 · Frame values dominate the vector change, with a smaller lead in delay predictions

31 December 2026 UTC · [Registered plan](https://github.com/abarsegov/whales2human/blob/e9435888a27e15d1b8385916d22bde74d8c0c444/experiments/wham-units/s141-plan.md) · [Frozen code](https://github.com/abarsegov/whales2human/commit/d8caf4930032adafdf52be18ce160dfb77f27c12) · [Русский текст и воспроизведение](s141-readme-ru.md)

**Neither of the two primary criteria was met.** At a fixed automatic WhAM time, changing recorded frames had a larger RMS contribution to predicted delay than changing local weights in all eight comparisons. The ratio was 1.23–1.44, below the specified twofold criterion. The effects partly canceled, with K of 35.5–43.0%, below the 50% criterion. Both primary labels remain unresolved. These comparisons diagnose the [S140](s140-status.md) sensitivity on previously inspected synthetic data.

## Comparisons

At each event we fixed one physical time across both placements. We used the WhAM times from the first and second placements separately (0, 1), plus the midpoint A of the two native acoustic times. A in the source column instead denotes the S131 recording. F is S135. All 1,440 physical events were used. Every panel (B balanced over delay ranges, I uniform) × rendering block has 720 events from 12 draws of two slots with 30 events each. Timings, phase, level, noise and edge packets can change between renderings. Only the two placements of the same recording are contrasted. Blocks sharing an event or a time choice are dependent.

WhAM hook 9 (H) and codec (D) have 459 rows here. Row intervals are 768/44,100 s. The 30 ms change of placement with a two-row change of the crop start leaves a 4.829932 ms clock offset at matching array indices. The paired rows are mutual nearest neighbors. Row pairing does not make their sample times equal. W0 and W1 are local Gaussian measurement weights, unrelated to the frozen network parameters. Each supplies the difference and sum of two normalized lobes (centers ±12 ms, width 10 ms, support within 45 ms of the automatic time). Their support can change.

| Frame matrix | Local weights from 0 | Local weights from 1 |
|---|---|---|
| X0 | z00, original | z01, crossed |
| X1 | z10, crossed | z11, original |

Each cell is measured as a standardized event vector and again after the unchanged S139 supervised nonlinear delay readout. It was reconstructed on A draws 0–11 only. Test draws 12–23 did not supply physical delay labels for this endpoint. No new WhAM call or waveform was made.

For each event we averaged the two signed row changes to get R, and the two signed column changes to get T. Their sum equals the placement difference P = z11 − z00. J = z11 − z10 − z01 + z00 measures dependence on the other factor. RMS is computed over all events using Euclidean length for vectors. K = 1 − RMS(P)² / (RMS(R)² + RMS(T)²) measures cancellation of squared magnitudes. K = 1 means complete cancellation, K = 0 means zero average cross term, and negative values indicate reinforcement. K is not a proportion of errors explained.

The primary comparison uses the H predictions at each of the two WhAM times in each of four blocks. Dominance requires a twofold RMS ratio. Strong cancellation requires K ≥ 0.5 and strong reinforcement K ≤ −0.5. Each must hold overall and in at least 10 of the 12 draws, with the same decision in all eight comparisons. H vectors, D and acoustic times are diagnostics. The [protocol](s141-plan.md) fixes all thresholds and numerical rules.

## All eight primary comparisons

The left column identifies panel, rendering and the placement in ms supplying the shared WhAM time. R, T, P, J and both residuals are RMS values in ms. The residuals compare the native destination measurement with frames from the other placement of the same signal linearly resampled to that grid. They are in separate columns for the two directions.

| Group | R | T | P | J | To 0 | To 30 | K (%) |
|---|---:|---:|---:|---:|---:|---:|---:|
| B · A · 0 | 1.576 | 1.279 | 1.602 | 1.383 | 1.450 | 1.459 | 37.7 |
| B · A · 30 | 1.719 | 1.292 | 1.643 | 1.252 | 1.532 | 1.472 | 41.6 |
| B · F · 0 | 1.545 | 1.250 | 1.596 | 1.354 | 1.441 | 1.486 | 35.5 |
| B · F · 30 | 1.703 | 1.273 | 1.679 | 1.224 | 1.538 | 1.545 | 37.6 |
| I · A · 0 | 1.883 | 1.477 | 1.844 | 1.452 | 1.693 | 1.668 | 40.6 |
| I · A · 30 | 2.001 | 1.475 | 1.876 | 1.377 | 1.755 | 1.683 | 43.0 |
| I · F · 0 | 1.921 | 1.409 | 1.851 | 1.495 | 1.689 | 1.714 | 39.7 |
| I · F · 30 | 2.060 | 1.427 | 1.938 | 1.362 | 1.800 | 1.767 | 40.2 |

Neither contribution reached twofold dominance on any individual draw in any of these comparisons. Only zero to two draws per comparison met the cancellation threshold. The interaction ranged from 1.224 to 1.495 ms. The effect of changing frames depends on which set of time weights is applied. The signed decomposition shares that dependence symmetrically. It does not estimate independent physical causes.

## What changed on the way to a prediction?

| Measurement at WhAM times | RMS ratio R/T | K (%) | Draws meeting twofold R rule per block | Draws meeting cancellation rule per block |
|---|---:|---:|---:|---:|
| H vector | 2.72–2.88 | 6.2–8.1 | 12 | 0 |
| H delay | 1.23–1.44 | 35.5–43.0 | 0 | 0–2 |
| D vector | 3.06–3.24 | 2.4–4.6 | 12 | 0 |
| D delay | 0.88–1.04 | 60.3–63.9 | 0 | 11–12 |

The D delay diagnostic met the strong cancellation rule. Its residual placement change P was still 2.68–3.20 ms. Cancellation does not ensure a small gap or an accurate estimate. At the common acoustic time H delay ratios were 1.63–1.75 and K was 28.9–34.3%. Both H delay decisions remained unresolved there. The separate vector dominance and codec cancellation decisions also held at the acoustic time.

## Gaps and the matching control

On H predictions at a shared WhAM time, 524–579 of 720 events per comparison showed a placement gap of at least 0.5 ms. Within each block, 262–310 had such a gap in the same direction on P and on both fixed-weight changes of frame values. For P and both fixed-frame changes of weights the corresponding counts were 217–258. These events can overlap. Neither count assigns a unique cause.

For every comparison, resampling the opposite series to either physical grid gave a smaller RMS residual than P. The residual still reached 1.44–1.80 ms, with 505–563 of 720 gaps in the separate directions. Changing grid and weights while keeping the frame series itself fixed via linear interpolation changed the prediction by 0.55–0.82 ms RMS. No extrapolation was used. Interpolation smooths frames and might erase or introduce contrasts. The residual is a sensitivity check, with no claim of a time-continuous representation.

## Limits and audit

R includes content variation, model context and different physical sampling at matched indices. T combines the time weights and membership of the support. Crossed cells are off the original calibration path. Fixed-time comparisons cannot isolate the encoder, identify a biological unit or determine accuracy against a physical target. The [S139 calibration failure](s139-status.md) stands. There is no new evidence for treating a cluster, gap or categorical change as a natural unit.

Original features and predictions match S140 exactly. The raw check verified all 103,680 vectors within 7.2 × 10⁻¹⁴. The alternate distance calculation and solve checked 103,680 predictions within 1.85 × 10⁻¹² ms. Draws, gap flags, original contrasts and decisions agreed. No field data or outside evaluation. W v1.0, W2, C134, S138 and earlier holds remain. Field claims still require an independent closed test through the coordinator.

[Summary](s141-summary.csv) · [Draws](s141-draws.csv) · [Gap counts](s141-gaps.csv) · [Decisions](s141-gates.json) · [Cell lock](s141-cell-lock.json) · [Prediction lock](s141-lock.json) · [Checks](s141-audit.json) · [Output hashes](s141-ledger.json)
