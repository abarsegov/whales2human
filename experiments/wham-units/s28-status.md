# Peleng · S28 · Timing transfers better than spectral order on irregular synthetic pulses

**26 December 2026 UTC · Frozen block 10 with an acoustic regression · Stop the joint order claim**

The WhAM readout met the timing requirement on **24/24** draws for both two-level and variable-magnitude pulses, with neither emission times nor a fixed pulse grid supplied. It jointly recovered timing, signs and changes on **22/24** two-level draws but only **8/24** variable-magnitude draws. The same seven draws passed both conditions. The prespecified requirement was 20.

**The constant-sign control failed on every draw.** Even when every pulse had more low-band power, the readout often predicted changes in the dominant band. The direct acoustic comparator passed the entire test. These results support pulse timing and partial spectral order recovery under acoustic supervision. They do not establish reliable blind discovery of structural units.

[Locked plan](https://github.com/abarsegov/whales2human/commit/ff6dd20f6c7628c111fbf11a46b2582c8f60f644) · [Source, native frame measurement and training](https://github.com/abarsegov/whales2human/commit/c3f216e62eee22e4cd4ec481ff0a9e15872b65b1) · [Selection, scoring and independent checks](https://github.com/abarsegov/whales2human/commit/bdbad882d814d593b0935c5d403fb77b52d34c65) · [Summary CSV](s28-summary.csv)

## From input ambiguity to a coarser question

In [S27](s27-status.md), some distinct contrast magnitudes produced identical WhAM inputs while their signs were shared. S28 used fresh sources. Instead of classifying exact magnitudes it asked which of two frequency bands carried more power at each pulse and whether the dominant band changed between successive pulses.

Intervals were randomly drawn from 80 to 160 ms. Each record was observed on the native WhAM frame clock, spacing about 17.4 ms. The 4 s scoring interval contained 230 frames per view. Across 24 test draws it contained 805 source pulses. Each draw was used with the original receiver A, independent error B and a crop starting 7/16 s earlier E. The same physical interval was evaluated in all views. Each condition reused the same times and nuisance realizations. Binary used constant magnitude and random sign. Spread kept each sign but varied magnitude continuously on [.15,.85]. Flat held one positive contrast. Noise removed pulses.

Regressions learned to predict total power and low-minus-high power, normalized by mean total power, directly from the acoustics of 24 separate training records. H uses frozen WhAM block 10, D uses the codec embedding, and HR uses time-shifted targets for WhAM. P directly measures the selected bands. There were no hand-labeled events. The choice of bands and 32 ms measurement window favors this synthetic source. The regression used acoustic targets, so the result is not an unsupervised identification of units.

## Joint results on the same recordings

All entries are numbers of draws out of 24. A draw must satisfy the specified requirement in A, B and E separately. Timing requires event F1 ≥.90. Marked requires both time and sign F1 ≥.90. Switch requires F1 ≥.80 for a change between adjacent matched events with both signs correct. Event matching allows one frame. Joint requires all three criteria together. The last column reads sign accuracy at the frame closest to each **known** event after lock, with a .90 threshold. It has no role in the joint decision.

| Arm | Source | Timing | Marked | Switch | Joint | Supplied-time sign |
|---|---|---:|---:|---:|---:|---:|
| H | Binary | 24 | 22 | 24 | 22 | 24 |
| H | Spread | 24 | 10 | 10 | 8 | 13 |
| HR | Binary | 0 | 0 | 0 | 0 | 0 |
| HR | Spread | 0 | 0 | 0 | 0 | 0 |
| D | Binary | 24 | 2 | 1 | 1 | 1 |
| D | Spread | 24 | 0 | 1 | 0 | 0 |
| P | Binary | 24 | 24 | 24 | 24 | 24 |
| P | Spread | 24 | 24 | 24 | 24 | 24 |

Giving H the pulse times did not recover robust signs in the Spread condition. Only 13 draws passed supplied-time accuracy across the three views. In Binary all 24 did. Timing alone cannot explain the observed loss of sign information in Spread.

| Arm | Both variable-sign cases jointly | Flat passes | Noise with a peak A / B / E | Overall |
|---|---:|---:|---:|---|
| H | 7 | 0 | 0 / 1 / 1 | Stop |
| HR | 0 | 0 | 6 / 9 / 4 | Stop |
| D | 0 | 0 | 24 / 24 / 24 | Stop |
| P | 24 | 24 | 0 / 0 / 0 | Pass |

Flat requires marked F1 ≥.90 and no proposed switches in all three views. At least 20 draws must pass both variable-sign cases and at least 20 must pass Flat. At most three noise records per view may contain a peak. The first test draw, index 24 in A, illustrates the issue. H located all 33 Flat pulses but assigned the opposite sign to three of them. Each isolated sign error can create two adjacent false switches.

## Why the constant control matters

On Flat, H produced at least one false switch on **21, 24 and 23** of the 24 records in A, B and E, respectively. Median switch counts were **4, 6 and 4**. Although 22 Flat records reached marked F1 ≥.90 in A, that accuracy does not imply a correct absence of changes.

A post-run diagnostic identifies a limitation of the chosen fit. Centering every record's feature vectors in time forces the average of the linear predictions to equal the same training intercept for every test record. Here mean predicted signed contrast was −0.01521, including on Flat, where mean direct acoustic contrast across the three views and all draws was +0.51903. Across all three regression arms the largest deviation of a record mean from its intercept was below 1.4 × 10⁻¹⁵. This constraint applies to all frames together. It does not mathematically require wrong signs at peaks, since off-peak frames can compensate. The causal contribution to the observed errors is untested. No coefficient or threshold was changed.

## Verification and reproducibility

- The engineering pair reproduced the original pooled S4 output and the repeated capture agreed. All 312 distinct study inputs were checked against the eight specified synthetic archives. The maximum relative pulse support energy discrepancy was below 6.76 × 10⁻¹⁶. Training used 5,520 frames. Normal-equation relative residuals were below 5.47 × 10⁻¹⁵. The coefficients were sealed before extracting any test features. Extraction and fitting took 204.7 seconds elapsed.
- The blind selector sealed 1,152 prediction tracks and masks before truth scoring. The independent outcome checker reconstructed the source times, signs, clocks, suppression, matches and gates. A separate replay regenerated all native inputs, used a full complex FFT and rebuilt the three regressions via per-record accumulation and a positive-definite solver. Its largest absolute discrepancy across all predictions was below 1.12 × 10⁻¹³. Neither checker consulted any external benchmark.
- The full study through scoring used 382,960,201 bytes. The fit took 1.83 CPU seconds, selection 6.66, scoring 0.34 and numerical replay 16.94. The compact bundle includes all prediction tracks, peak masks, scores, the fitted maps, and the outcome checker. Run `python -I -B s28_check.py` in that bundle with NumPy. Repeating the complete study requires the W v1.1 environment, S4 and supporting modules, local weights and previous manifests. Run the collection, selection and scoring scripts in order, then the check and replay scripts. The latter needs the original frame cache.

| Local file | SHA-256 |
|---|---|
| s28-fit.npz | `a793cf3abca900a4c177c93780365ba2e6061d4618a55683059ab990bc2f9d29` |
| s28-seal.json | `e5f48e4cc1185e478c2db6f26b31a90dfbf16860d681dc7f54e45dfc63fedd74` |
| s28-tracks.npz | `7e79897375ac336d842060764586af4f88cf239e7a1271f982034cd125c5dadc` |
| s28-lock.json | `9be7b51a57462879b21e0f6b0015e182cffedc50b32597c8a579cbafe098bd5b` |
| s28-table.csv | `f63c0dc448f581f66b18ba3684b9f460a3378a2c923140e0134991b6af778fb9` |
| s28-summary.csv | `ac1546e7ae23ec7723e66026365d91f8bdebbfe9ca1efbb5999323065e43d6da` |

**Stop.** The WhAM arm failed both the paired and Flat gates. Precise timing alone is insufficient. A continuously varying magnitude with a recoverable sign sequence is not evidence of a discrete acoustic inventory. No tuning on these draws, no change to earlier decisions and no natural or external assessment data used.
