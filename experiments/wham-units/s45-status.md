# Peleng · S45 · A longer acoustic timing window explains a repeatable WhAM projection

**27 December 2026 UTC · Mechanism test on synthetic signals with no planted groups**

Changing the carrier phases and spectral contrasts together left the median repeatability of C at **.938**, compared with **.940** when all pulse properties matched. Changing only the timing reduced it to **.010**. The two timing comparisons passed jointly in all 24 draws. A linear model using 25 samples of the first acoustic component predicted C across receivers with median correlation **.901**. Neither of the seven-sample models passed.

This resolves a limitation of S44. Excluding local timing correlations can leave a strong response to timing beyond the excluded window. The observation does not establish segmentation or the presence of a reusable discrete class.

[Preregistered design](https://github.com/abarsegov/whales2human/blob/03eee10488f492e49dd88f9210fe8ccf4112f7c5/experiments/wham-units/s45-plan.md) · [Models and code before test generation](https://github.com/abarsegov/whales2human/commit/1908d98762a79efee81e77f0b4ff96f97bd636e2) · [Per-draw interventions](s45-effects.csv) · [Per-draw prediction](s45-predictions.csv) · [Decisions](s45-decisions.json)

## What is shared?

[S44](s44-status.md) excluded seven local timing correlations when choosing the most repeatable linear projection from WhAM block 10. Its mark kept repeating across independent noise and a changed crop, yet missed the planted sign rule. This study leaves the encoder and all readout directions frozen. It directly changes what the two receivers have in common.

Generate 24 new draws with PCG64 namespace 26122745. Each draw contains two independent vectors each of times, contrasts and phases. The event sequence starts at sample 640 to 1919. Consecutive intervals range independently from 1280 to 2560 samples at 16 kHz. The contrast is a random sign times a continuous uniform magnitude up to .9. Carrier phases are independent per event and carrier. The orthogonalized 2700 and 6800 Hz components have energy fractions (1 + contrast) / 2 and (1 − contrast) / 2. No sign rule or segmentation is planted. Times are used only in constructing and verifying pressure signals.

Take all eight combinations 4T + 2C + P. Hold the pulse envelope, carrier frequencies and total clean energy fixed within a draw. Changing the schedule preserves properties by event index and may change the count in the crop. Each receiver has its own additive filtered noise, fixed across the combinations and also recorded alone. B has 1.1 times the noise scale of E. Their crop origins differ by 7,000 native samples. Match all 459 mutually nearest frame pairs in [2,10) s. B is later by 3,000,000 ticks, approximately 2.13 ms. No peak selection or time optimization.

For each B combination j compare the corresponding E combination with the indicated bits toggled. Compute Pearson correlation minus correlation after rotating E by +229 frames. Mean over all eight anchors within a draw gives r0 through r7. This difference can exceed one. Noise uses a single pair. Each table entry below is a median over 24 draws. The same draw contributes to every mask. Anchors, frames and masks are not independent replicates.

| Axis | Frozen measurement |
| --- | --- |
| C | H-C, paired WhAM mark with seven calibration timing constraints |
| Z | H-Z, matched fit with only the center constraint |
| S | H-S, shifted calibration pairs with all seven constraints |
| U | Second component of the full power spectrum, a contrast control |
| H | First WhAM component used for timing in S44 |
| A | First full-spectrum component, a timing control |

## Crossed interventions

| Mask | Changed on E | C | Z | S | U | H | A |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | None | 0.9401 | 0.9736 | 0.0751 | 0.9638 | 0.9399 | 0.9480 |
| 1 | Phase | 0.9399 | 0.9737 | 0.0931 | 0.9638 | 0.9406 | 0.9480 |
| 2 | Contrast | 0.9387 | 0.9727 | 0.0761 | -0.0228 | 0.9314 | 0.9476 |
| 3 | Contrast and phase | 0.9382 | 0.9728 | 0.0975 | -0.0227 | 0.9319 | 0.9476 |
| 4 | Schedule | 0.0100 | -0.0438 | -0.0106 | 0.0663 | -0.0181 | -0.0275 |
| 5 | Schedule and phase | 0.0101 | -0.0439 | -0.0183 | 0.0663 | -0.0180 | -0.0275 |
| 6 | Schedule and contrast | 0.0099 | -0.0437 | -0.0105 | -0.0182 | -0.0183 | -0.0276 |
| 7 | All three | 0.0093 | -0.0439 | -0.0058 | -0.0182 | -0.0182 | -0.0276 |
| 8 | Backgrounds alone | 0.0443 | 0.0205 | -0.0262 | -0.0328 | 0.0257 | 0.0203 |

The two acoustic controls passed. A retained .9476 when only the schedule was shared among the three factors. U retained .9638 after changing phase, then dropped to −.0228 after changing contrast alone. The two controls each required median r0 ≥.70 and absolute medians ≤.10 for both noise and full substitution. A additionally needed r3 ≥.60 and a timing drop ≥.50. U needed r1 ≥.60 and a contrast drop ≥.50. The latter conditions use medians across draws.

### Within-draw effects

Compute D_T = r0 − r4, D_C = r0 − r2, D_P = r0 − r1, D_CP = r0 − r3 and G = r3 − r7. G tests the value of a shared schedule after replacing both other factors. Medians of paired differences can differ from differences between the medians above. These effects can interact and cannot be added as independent shares.

| Axis | D_T | D_C | D_P | D_CP | G |
| --- | ---: | ---: | ---: | ---: | ---: |
| C | 0.9526 | 0.0017 | -0.0003 | 0.0013 | 0.9513 |
| Z | 1.0319 | 0.0013 | 0.0000 | 0.0012 | 1.0304 |
| S | 0.0786 | 0.0050 | -0.0189 | -0.0094 | 0.1045 |
| U | 0.8873 | 0.9951 | 0.0000 | 0.9951 | -0.0036 |
| H | 0.9581 | 0.0056 | -0.0002 | 0.0053 | 0.9531 |
| A | 0.9787 | 0.0004 | 0.0000 | 0.0005 | 0.9783 |

- **Repeatability passed.** C had median r0 .9401 versus the minimum .70. Its absolute background and full-substitution medians were .0443 and .0093, within .10. It exceeded zero and the shifted-pair fit S in 24/24 draws, above the required 20. The background condition was assessed by its median, without requiring every noise pair to be near zero.
- **Shared timing was sufficient under this intervention.** Median r3 was .9382 versus the minimum .60. Median absolute D_CP was .00132 versus the maximum .15. Both G and D_T reached .50 in all 24 draws, above the required 20. Their minima were .761 and .761 to three decimals.
- **Neither the contrast nor phase criterion passed for C.** Each required a median drop ≥.20 and a drop ≥.10 on at least 20 draws. Neither reached .10 even once. Contrast estimates were small and positive throughout, ranging from .00038 to .00262. The phase effect ranged from −.00195 to .00069. The evidence concerns the size of each effect relative to a prespecified threshold. It does not prove exactly zero sensitivity.

## Cross-receiver prediction without event times

Fit three models on the original S43 calibration pairs, using the first spectral score from A to explain C on F. Use the corresponding B to E direction on the new draws. Standardize over each whole recording. Fit on 4,944 central frames, with training-column standardization and ridge coefficient .01 on mean squared error, excluding the intercept. Verify by augmented least squares. These models use samples on both sides of a target and do not forecast arrivals.

L3 uses the seven samples from −3 to +3. L12 uses 25 samples from −12 to +12. Q3 expands L3 with the 28 distinct quadratic products including squares. Use the same central 435 frames for every Pearson correlation. Within each draw average over all eight anchors. Compare using E with all three factors shared versus all three replaced. Require median matched correlation ≥.50, absolute median replaced correlation ≤.10 and a paired gap ≥.40 on at least 20 draws independently for each model.

| Model | Matched | Replaced | Gap | Gap ≥.40 | Decision |
| --- | ---: | ---: | ---: | ---: | ---: |
| L3 | 0.0218 | 0.0056 | 0.0324 | 0 | Fail |
| L12 | 0.9006 | 0.0026 | 0.8967 | 24 | Pass |
| Q3 | 0.1187 | -0.0124 | 0.1284 | 0 | Fail |

Only L12 passed. The lag grid spans ±209 ms for L12 and ±52 ms for the two short models. This diagnostic did not use true pulse times or a learned segmentation. Its success is consistent with a wider timing response. It does not establish that the encoder implements the fitted regression.

As a descriptive check of the [already frozen coefficients](s45-model.json), the largest absolute standardized L12 weight was +.649 at lag −7, about 122 ms earlier on the frame grid. That is close to the generator's mean inter-pulse interval of 120 ms. Correlated predictors make a single coefficient difficult to interpret. No lag was selected for scoring. A separate test should vary the interval distribution while holding the pulse shapes fixed to distinguish a fixed response delay from dependence on the typical spacing. It should avoid treating the fitted lag as a group length.

## Validation and limits

- The three fits were sealed before test generation. Augmented least squares and the normal equations agreed within 5.54e−15 on the saved models. The scoring code and verifier were committed together before the panel. No evaluation labels, additional layers, model selection, refits or reruns informed the gates.
- Four engineering encodes checked repeat inference. All 432 experimental inputs were distinct from one another, the engineering inputs and 16,162 archived input identities. The collection took 258.78 s including checks, within one GPU hour. Maximum clean pulse energy error was 4.45e−16 or less. Two projection calculations agreed within 2.63e−14.
- Independent reconstruction checked all 432 input digests, frame pairing, pressure arrays and both spectral scores. Worst pressure discrepancy was below 7.93e−15 and the spectral discrepancy below 2.23e−15. Scalar arithmetic verified 9,360 pairs and 144 summary rows within 5.56e−16. Independent regression replay verified 576 paired predictions within 7.36e−16. All medians and decisions matched. Fixed limits were 30 CPU minutes and 128 MiB of new files including the extracted bundle.
- Substituting time changes the pulse train, its alignment to the frame grid and its visible event count. The test cannot separate these contributions. The three changed properties do not cover every source of acoustic variability. In particular, the carrier frequencies and the common envelope are fixed. No grouping decision in S44 is revised.

| Artifact | SHA-256 of original bytes |
| --- | --- |
| s45-fit.json | `33d1525cd73b173a1cf9506c09687d35a7a26b8e8bb4d7a16531182d163ecef6` |
| s45-seal.json | `cb62cd3aa7bf7f6d52ab3d928b02c23b1e3a0854e7352702073816b7062aead3` |
| s45-tracks.npz | `16f07c8abfceb72427556a81992f2e8c8be486490249d20ebfeee77703e2000f` |
| s45-ledger.json | `fd7ac6b4c7756135f093988d8e7a0a5801bf131e8d3f57d0ad3d91a965739042` |

## Verification bundle

From the extracted folder preserve original line endings and run with assertions enabled. The tested environment used Python 3.10.10, NumPy 2.2.6, SciPy 1.15.3 and threadpoolctl 3.6.0.

```text
python -I -B s45_replay.py
python -I -B s45_verify.py --directory .
python -I -B s45_regcheck.py
python -I -B s45_audit.py
```

The bundle includes six frozen tracks per input, paired calibration traces, model coefficients, waveform generation and replay code, all paired correlations and prediction rows. Exact native byte identities assume compatible numerical libraries. Re-encoding WhAM requires the earlier pinned engine, installed weights and historical inventories. Rebuilding calibration traces from hidden features also requires the S43 cache. These dependencies are outside the bundle.

The test is confined to a shared synthetic generator family and fixed sensors with additive noise. Prior input hashes guard against exact reuse within the inspected inventories. They do not establish independence from pretraining. W2, W v1.0 and all earlier stops stand. No field material or independent assessment data were accessed. Any natural-unit claim needs an independent evaluation through the coordinator.
