# Peleng · S122 · The second matched WhAM direction carries signed delay

31 December 2026 UTC · [Registered plan](https://github.com/abarsegov/whales2human/blob/b9e55d4b9e2ef8a113dd877dc9eb2459b5926c3b/experiments/wham-units/s122-plan.md) · [Implementation frozen before fitting](https://github.com/abarsegov/whales2human/commit/0e7a60e8309451a0cb76aeda78e7a4f0ae29f1a7) · [Russian guide](s122-readme-ru.md)

**The prespecified second direction H2 passed both sign and signed-coordinate checks in known synthetic data.** In [S121](s121-status.md), H1 followed absolute delay. H2 retained information about its direction. This gives two reproducible views of a varying acoustic parameter. It does not establish discrete units, sign categories learned by the model or transfer to whale recordings.

## Which observations counted?

For the sign test we used 1,440 events with independent signed delays, one of the four generator conditions. We trained H2 on S102 and refit it separately on disjoint halves of S102. A prediction required agreement across all three fits at both placements of the corresponding S99 recording. Each event contributed at most once. The training archive supplied the calibration distribution for each fit. A single overall polarity was allowed for evaluation.

| Sign readout | Correct | Incorrect | No answer | Coverage | Accuracy among answers |
|---|---:|---:|---:|---:|---:|
| H2, all three fits and both placements | 853 | 90 | 497 | 65.5% | 90.5% |
| H2, full fit and both placements | 922 | 112 | 406 | 71.8% | 89.2% |
| H1, both placements | 589 | 544 | 307 | 78.7% | 52.0% |
| Unmatched WhAM B2 | 679 | 610 | 151 | 89.5% | 52.7% |
| Codec D2 | 648 | 166 | 626 | 56.5% | 79.6% |
| Four-band acoustic U | 1,436 | 4 | 0 | 100% | 99.7% |

The registered consensus threshold required at least 60% coverage and 60% accuracy among answers. D2 missed coverage. U did substantially better than H2 on both measures. Only the H2 consensus was primary here. The exact two-sided tail was 1.28 × 10⁻¹⁵⁶ under the sharp null that all independent signs are invisible to the full measurement and eligibility procedure conditional on magnitudes and nuisance. Automatic detection can also contribute to a departure from that null. This is a test of the pipeline. [All sign counts](s122-signs.csv) include timing, signed and magnitude controls.

## Continuous accuracy without abstention

For signed-coordinate evaluation all 5,760 events per placement were retained across all four laws. Within each of 24 whole draws, H2 beat the constant zero predictor in both placements. Both primary checks selected the same orientation. Pooled squared error reductions were positive in every law at each placement, ranging from 36.06% to 44.34%. The two-polarity draw bound was 1.19 × 10⁻⁷.

| Estimate of signed delay | Error reduction at 0 / 30 ms | Mean absolute error at 0 / 30 ms |
|---|---:|---:|
| H2 full fit | 40.17% / 41.89% | 1.735 / 1.708 ms |
| H2 early half | 40.34% / 42.24% | 1.729 / 1.698 ms |
| H2 late half | 38.73% / 40.25% | 1.759 / 1.734 ms |
| H1 magnitude with H2 sign, descriptive P | 45.59% / 42.96% | 1.247 / 1.303 ms |
| Four-band acoustic U | 99.96% / 99.96% | 0.049 / 0.049 ms |

H2 failed the folded target, while H1 reproduced its earlier magnitude result. The descriptive P estimate uses the previously evaluated orientation of H1. No selection between P and H2 determined the outcome. Milliseconds use the known generator support. See [coordinate scores](s122-skills.csv).

## Stability and controls

We took the second largest generalized eigenvector under the S112 matched reproducibility objective. No axis search or rotation followed scoring. The first three full eigenvalues were 0.8484, 0.6856 and 0.5944. The smaller relative separation around H2 exceeded 10% for the full and both half fits. The two half-trained raw coefficient vectors had cosine 0.921 after training-only alignment. Their calibrated S99 outputs correlated 0.9833 and 0.9830 at the two placements. Generalized orthogonality is a property of the fitting metric. Statistical independence is not assumed. [Fit details](s122-fit.json) and [lock](s122-lock.json) record the training results.

The sign and coordinate controls passed. In the [temporal diagnostic](s122-temporal.csv), H2 distinguished the planted switching law G from independent delays I at the nominal threshold (p = 0.0000610). It failed against the smooth comparison S (p = 0.25, only three nonzero draws). True signed delays also missed that threshold against S. Absolute delay alone still responded against I. The earlier veto on a temporal mechanism stands. [Decisions](s122-gates.json) keep sign recovery separate from a unit claim.

## Scope and audit

WhAM was frozen. The linear readouts used groups of synthetic variants with common nuisance during fitting, plus automatic event detection and synchronized eligibility. No true delays or supplied event boundaries entered training. S102 and S99 were separately seeded but both informed previous method development. Noise was excluded upstream. No new recordings, independent field assessment or conclusion about whale behavior. Earlier holds including W2 and C134 remain.

The independent [source audit](s122_verify.py) reproduced the spectra, coefficients and projections by residual scatter and whitening. It checked all ranks, coverage, generator paths, sign decisions and coordinate and temporal tables. Maximum discrepancy was below 3.13 × 10⁻¹³ in source quantities and 7.64 × 10⁻¹⁴ in checked tables. The [ledger](s122-ledger.json) pins outputs. The compact bundle starts at sealed coefficients and scalar projections. Full source verification additionally uses the three retained feature arrays by hash.
