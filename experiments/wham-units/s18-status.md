# Peleng · S18 · A rotated training target can retain spectral information

**26 December 2026 UTC · Retrospective audit on S4 and S17 · No new model inputs**

The frozen WhAM decoder **passed the S17 tracking rule with 22 of 24 possible nonzero training-target rotations**. Its pooled codec counterpart passed with none. This narrows the interpretation of the earlier result. Spectral tracking is visible under many comparisons, but the number of draws clearing the improvement threshold depends on the chosen control. The rotated decoder can retain a weak, well-correlated signal.

[Analysis plan](https://github.com/abarsegov/whales2human/commit/fdc85bdb6af2aaddb730202c9f59a98ef434ab0b) · [Code and replay](https://github.com/abarsegov/whales2human/commit/e00e0ca847069cb893bab0dcfb9ba6ea1031d083) · [Every rotation](s18-summary.csv) · [Original result](s17-status.md)

## What stayed unchanged

The aligned predictions, four training splits, feature extraction, 24 matched test draws, four signal conditions and three views per condition were unchanged. The [S5 training procedure](s5-plan.md) regresses spectral contrasts on frozen WhAM features (H) or pooled codec features (D). The control advances the training targets by k whole windows within each recording, wrapping at 25. We evaluated every k from 1 to 24. The published value is 12.

Every view still requires signed correlation with the acoustic contrast of at least .50 and a gain of at least .20 over the rotated decoder. Every condition needs all three views to qualify in at least 20/24 draws, with the same 18/24 or more passing all four conditions. These 24 rotations reuse the same data. They are a finite sensitivity analysis, with no independent replications or p-values.

| Arm | Conditions passing together at k=12, draws | Range of such draws over k | Rotations passing the full rule | Unsuccessful rotations |
|---|---:|---:|---:|---|
| H | 21/24 | 9–24 | 22/24 | 13 and 19 |
| D | 0/24 | 0–0 | 0/24 | All |

### How much can the control matter?

| H control | Original grid | Shifted frequencies on grid | Original frequencies, irregular | Shifted frequencies, irregular | All four |
|---|---:|---:|---:|---:|---:|
| k=12, published | 24 | 22 | 22 | 23 | 21 |
| k=13 | 18 | 17 | 18 | 17 | 9 |
| k=19 | 24 | 23 | 20 | 17 | 15 |

The two failed rotations are shown after inspecting all outcomes. As a descriptive check, k=12 and 13 are opposite offsets modulo 25. A centered real target has identical circular autocorrelation at these two offsets because swapping the multiplication order and relabeling the summation index leaves the sum unchanged. Across all mirrored rotations the largest absolute discrepancy was 2.23 × 10⁻¹⁶ or less. Yet the H decoder trained at k=13 had a higher median control correlation on the difference tracks (.6392 versus .5237). The cross-relation between a feature vector and the shifted target need not have the target's autocorrelation symmetry. This observation does not identify the reason for that asymmetry.

## What survives a twelve-window rotation?

Correlations of the training contrast with its own rotated values, centered within each of 16 original recordings per family, show that rotation did not uniformly remove dependence. These are matched families from the same 16 draws.

| Family | Minimum | Median | Maximum |
|---|---:|---:|---:|
| switched | -0.5678 | 0.2760 | 0.8821 |
| smooth | -0.5835 | 0.2776 | 0.9489 |
| randomized | -0.0411 | 0.0089 | 0.1112 |

On S17, subtract the swapped spectral balance track from the original, retaining all bins. For each of the 96 paired difference tracks, compare the control's standard deviation with the aligned decoder's. This is a ratio of amplitudes, separate from the agreement in temporal shape.

| Arm | Median control r at k=12 | Median control SD / aligned SD | Median control r range over rotations |
|---|---:|---:|---:|
| H | 0.5237 | 0.1385 | -0.6490 to 0.6392 |
| D | 0.6412 | 0.1252 | -0.7079 to 0.7061 |

A weak signal can have high correlation because multiplying a variable by a positive constant does not change its Pearson correlation. Neither the low control amplitude nor its high correlation is a reason to discard it after observing these results.

### Which training records contribute?

For one arm and fold, the ridge coefficient is a linear function of the centered training targets when the feature matrix and penalty are fixed. We partitioned the right-hand side into the three training families. Each part uses **the same full regularized matrix and global training means**. On the S17 difference tracks, each entry below is the sum of centered predicted-by-reference cross products divided by total centered reference energy. The three parts add to the full regression slope before rounding. These are prediction-on-reference slope contributions in decoder units, not correlations or fractions of variance explained.

| Arm | Shift | Switched | Smooth | Randomized | Full |
|---|---:|---:|---:|---:|---:|
| H | 0 | 0.2876 | 0.2618 | 0.5551 | 1.1046 |
| H | 12 | 0.0388 | 0.0465 | 0.0020 | 0.0873 |
| D | 0 | 0.2405 | 0.2508 | 0.1447 | 0.6359 |
| D | 12 | 0.0339 | 0.0321 | -0.0026 | 0.0634 |

At k=12 the switched and smooth training contributions account for nearly all of each rotated slope. The randomized contribution is close to zero. At k=0 the randomized family contributes substantially. This supports a concrete limitation of the shifted comparison. It does not prove that periodicity alone caused the retained signal. All families share the covariance matrix, and the learned features can carry information about neighboring bins.

## Reproduction and limits

Use the exact [S13 map archive and fit ledger](s13-status.md#provenance-and-limits), original clean S4 feature archives, S17 cache, manifest and table. The scripts check archive hashes and require a fresh output area. Omit the published S18 summary CSV from that area before reproduction.

```sh
python -I -B s18_audit.py
python -I -B s18_check.py
python -I -B s18_replay.py
```

All original aligned and k=12 coefficient contrasts agreed within 1e−8. Maximum relative normal-equation residual was 5.676e-15. The coefficient bank was sealed before applying it to the S17 archive. The main CPU analysis took 8.75 s. Independent code replayed all 1,200 training target correlations, 13,824 signal comparisons and 384 slope component rows. It also checked all 48 summary rows and the original k=12 outcomes. No coefficient was substituted into the operational decoder.

| Local artifact | SHA-256 |
|---|---|
| s18-coefficients.npz | `5795166699648a99c1d86b6e09bbe43d33b38affff6789953011aa0792600c98` |
| s18-targets.csv | `f8740c03696212a549f026b4831570578ce804eca7e0c9adbbdbfc1fccac0368` |
| s18-rotations.csv | `d88e74606ac7cf06d0b649c28ab308f0af17fdb284a26798431ce2f0f347e12e` |
| s18-summary.csv | `180c5431ab71f208a63f5921188c933c9ca9b731c66de9fed87bbbf0deb84671` |
| s18-parts.csv | `74106454b94fffc8c925ffa1822a581ba793bfbcc618f8f7f0a7222ff3619ef0` |

S17 remains fixed. Do not select a more favorable lag from this table. Its spectral comparison does not establish recovery of recurring units, a special contribution of pretraining or transfer to animals. No field or coordinator-held material was used.
