# Peleng · S121 · A common WhAM scale transfers absolute delay across simulations

31 December 2026 UTC · [Registration](https://github.com/abarsegov/whales2human/blob/3fd3b2eab56b6ec01ce2d9798a3a4f4939490493/experiments/wham-units/s121-plan.md) · [Frozen code](https://github.com/abarsegov/whales2human/commit/a651cdd3ebc62ddc1342ed98ad5e15920e442b36) · [Russian guide](s121-readme-ru.md)

**A single projection of frozen WhAM recovered absolute delay on the S99 development archive. The signed coordinate and temporal mechanism tests failed.** For every one of 24 draws the magnitude estimate improved on a constant 2.5 ms at both placements. Mean absolute errors were 0.625 and 0.648 ms. The ability to follow a varying acoustic quantity provides an alternative explanation for apparent structure. It cannot establish the number or existence of discrete units.

## What transferred

The matched direction H came from [S112](s112-status.md). Its training used groups of variants with common nuisance on S102. The new calibration pooled 23,040 anonymous S102 scalar observations without accessing delay values. The model remained fixed. At scoring, one empirical distribution mapped each eligible observation from a second archive, S99, to a coordinate z. Each S99 series entered separately with the original automatic detector and synchronized eligibility rule. Only one of 11,520 H observations lay outside the training range. The [scale table](s121-scales.csv) reports both within-record and between-record variation.

If the physical delay in milliseconds is d, the two evaluation targets are d/5 and 2|d|/5 − 1. Both are marginally uniform under the generator. A single global polarity was allowed per target and charged in the sign bound. For H the magnitude orientation was negative in every draw. Converting that estimate to milliseconds gives 2.5(1 − z). The numerical units use the known simulator support. The fitted distribution contains no physical timing labels.

| Primary H result | 0 ms placement | 30 ms placement |
|---|---:|---:|
| Squared error reduction for absolute delay versus 2.5 ms | 68.63% | 65.89% |
| Mean absolute error for absolute delay | 0.625 ms | 0.648 ms |
| Squared error reduction for signed delay versus zero | −93.93% | −92.06% |
| Mean absolute error for signed delay, default polarity | 3.204 ms | 3.171 ms |

The magnitude direction won on 24/24 draws, giving the nominal two-polarity sign bound 1.19 × 10⁻⁷. All eight combinations of generator and placement improved, with squared error reductions from 63.39% to 69.76%. Neither polarity won a single draw on the signed target. Negative values indicate larger squared error than the baseline. The result concerns the tested scalar predictor. Other projections might still retain signed information.

## What normalization changed

[All four calibrations](s121-skills.csv) used the same fixed axis and their own training distribution. Only the unmodified global version was primary.

| H calibration | Magnitude skill at 0 ms | Magnitude skill at 30 ms |
|---|---:|---:|
| Global G | 68.63% | 65.89% |
| Per-record mean removed C | 65.69% | 63.44% |
| Within-record spread equalized R | 68.20% | 65.39% |
| Both changes Z | 65.47% | 62.89% |

Global calibration improved on Z by about three percentage points. All versions retained a substantial magnitude signal and all failed signed transfer. Removing normalization alone cannot explain the signed failure.

The unmatched WhAM direction B failed both coordinate tests. The codec D gave magnitude skills of 8.15% and 10.25%, below the 25% threshold. The four-band acoustic control U recovered signed delay with 99.96% skill and 0.049 ms mean absolute error. Its simple signed mapping was evaluated against the same targets, without an extra absolute-value operation. The preceding interval T passed neither target. The exact signed and folded fixtures each passed only their own target. Coordinate controls passed.

## Temporal veto

[Temporal comparisons](s121-temporal.csv) used the calibrated coordinate as input to the known-law scores and weighted a draw only if both renderings and placements agreed on the direction. The prespecified one-sided threshold was 0.025.

| Global input | Frequent switching vs smooth | Frequent switching vs independent |
|---|---:|---:|
| Matched WhAM H | 1 | 0.00781 |
| Acoustic U | 0.02551 | 5.96 × 10⁻⁸ |
| Signed truth Y | 0.04608 | 5.96 × 10⁻⁸ |
| Folded truth M | 0.06931 | 0.00098 |
| Preceding interval T | 1 | 1 |

The easy comparison for H drew nonzero weight from only seven of 24 draws. Folded truth also passed this comparison, consistent with the magnitude imbalance documented in [S118](s118-status.md). H had no positive weight against the smooth control. Even signed truth missed the required threshold there. **Stop any inference of discrete switching.** The coordinate result and this temporal veto are separate [decisions](s121-gates.json).

## Limits and reproduction

S102 and S99 are separate seeded synthetic archives from a shared simulator. Both were previously inspected during development. Grouped training and synchronized coverage are extra information. The 5,760 transfer observations per placement share timing and other nuisance across variants. Tests use 24 whole draws. Thresholds are development diagnostics. No independent field assessment, animal transfer, raw noise classification or inference about the absence of structure follows. Noise-only series were ineligible before these computations. Earlier stops, W2 and C134 remain.

The [anonymous lock](s121-lock.json) pins raw projections and training ranks before opening the new assignment lookup. Restoring the old within-series normalization reproduced S112 scores within 7.55 × 10⁻¹⁵. The [independent verifier](s121_verify.py) separately multiplied the source blocks, checked clocks and coverage, regenerated both banks of delays and recomputed all ranks, losses and swap counts. Projection discrepancies were below 8 × 10⁻¹⁵ and checked table errors below 2.23 × 10⁻¹⁵. The [ledger](s121-ledger.json) pins outputs. The compact archive includes the raw scalar projections, fitted ranks, draw-level table and all figure data. Source reconstruction uses the retained S99, S102 and S107 arrays by hash.
