# Peleng · S41 · Does the acoustic baseline need a frequency split at inference?

**27 December 2026 UTC · Synthetic calibration and transfer only**

**No, on these fixed carriers.** A linear fit to the full spectrum recovered the planted rule in all 24 draws of each positive case. The frozen WhAM readout passed the constant-contrast case and fell below the prespecified sensitivity threshold in all three variable-contrast cases. Both methods rejected every control draw. Neither result establishes that an unlabeled contrast can be discovered.

[Plan before fitting](https://github.com/abarsegov/whales2human/blob/b228f6a12bcfe47870a966a28c8e0e20928a9962/experiments/wham-units/s41-plan.md) · [Training and SVD verification](https://github.com/abarsegov/whales2human/commit/4ce9554bf6d430f6ad98a6ac7ae6aec45b57be71) · [Frozen prefix choices](https://github.com/abarsegov/whales2human/commit/a46c56d4f8d1b4b59b26b41e4d34bc2ce57435be) · [Forecast and verification code](https://github.com/abarsegov/whales2human/commit/b062b95d5412aff963752b50a75041b28aa4958f)

## What the comparison isolates

[S40](s40-status.md) left a possible explanation for the power baseline's advantage. That detector knew the frequency partition at inference. Here, H-G uses a frozen linear projection of WhAM block 10. A-G uses all 257 unscaled power bins of a 512-sample window. Both fits use the **same 24 calibration waveforms, 5,520 frame centers, two continuous responses and ridge rule**. Frequency bins are neither selected nor grouped in A-G. The known-band power method P is a separate comparison. HR-G uses shifted training responses. The Oracle sees true times and signs with no group boundaries.

The targets are normalized total power and signed power difference from a preselected frequency split. This gives both probes supervision about the contrast. Neither receives event or group boundaries. Matching downstream supervision does not equalize WhAM pretraining, input context, feature dimension or inductive bias. The comparison tests a single frozen readout and a local acoustic baseline on a task defined by spectral contrast.

### What A-G learned

The fit uses per-training-record feature centering, target mean as bias and a ridge penalty of 0.1 times the mean diagonal of the centered Gram matrix. There is no fitting on test records. The real FFT calculation and an independent complex FFT differed by at most 2.85e−14 in power. The SVD solution and normal equations agreed within 4.14e−14 on all calibration scores. The [calibration commitment](s41-calibration.json) was recorded before generation of the study inputs.

The largest positive and negative coefficients for signed contrast fell at 2,718.75 Hz and 6,812.5 Hz. These are within one 31.25 Hz bin of the generator carriers at 2,700 and 6,800 Hz. This descriptive inspection of [all coefficients](s41-weights.csv) had no role in the decision or feature selection. It shows how a regression can recover the distinction from the supplied labels on this generator.

## Locked test

Use 24 new draws (PCG64 namespace 26122741) with the full additive noise of S40 Intact. The four positive cases share the rule that the signs of each disjoint triple have constant product. Absolute contrast is constant in Binary. M0 and M2 have matched first and second moments of absolute contrast, with two weak values per randomized ten in M2. Uniform has continuous magnitudes while preserving the discrete sign rule. Random signs, smooth drift, noisy rotation, exact rotation and noise alone are controls. Flip preserves grouping but reverses the sign rule, testing persistence of the old rule.

In [2,10) s use the S39 conditional search over detected peaks, widths two through four, all offsets and both orientations. All choices are locked before continuation. WhAM input ends no later than 11 s. Both continuation detectors use 512-sample windows every 256 native samples, earliest maxima over seven positions, the same two-step guard at 10 s and an unscored bridge until 12 s.

- **A receiver, primary.** Apply the full-spectrum linear fit with fixed training offsets and threshold 2. This path uses no frequency cutoffs at inference.
- **P receiver, sensitivity test.** Apply the previous known-band threshold and sign detector. Locked prefixes stay fixed. This tests whether A-G needs its own measurement rule in the continuation.

The prediction target on [12,20) s is the sign conditional on a detected event. It does not include arrival times. Require ≥48 scored marks and log probability at least log(100) above each of 20 rivals, including shifted partitions, fair signs, persistence and the matched continuous phase model. For positives require true orientation, width three and group F1 ≥ .90 in both intervals on every view. A control counts any transfer in any view. Two noise streams, two input crops, the ten cases and two continuation detectors are paired. The unit is the draw. No pooling with earlier studies.

## Transfer and controls

The first four case columns count all-view correct detections out of 24, with a minimum of 20 per case. The last six count any-view control calls out of 24, with a maximum of three per case. The receiver column identifies how future observations were measured. The readout column identifies how the prefix was read.

| Receiver | Readout | Binary | M0 | M2 | Uniform | Random | Drift | Wave | Spin | Noise | Flip |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A | H-G | 24 | 16 | 12 | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| A | HR-G | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 5 |
| A | A-G | 24 | 24 | 24 | 24 | 0 | 0 | 0 | 0 | 0 | 0 |
| A | P | 24 | 24 | 24 | 24 | 0 | 0 | 0 | 0 | 0 | 0 |
| A | Oracle | 24 | 24 | 24 | 24 | 0 | 0 | 0 | 0 | 0 | 0 |
| P | H-G | 24 | 16 | 12 | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| P | HR-G | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 5 |
| P | A-G | 24 | 24 | 24 | 24 | 0 | 0 | 0 | 0 | 0 | 0 |
| P | P | 24 | 24 | 24 | 24 | 0 | 0 | 0 | 0 | 0 | 0 |
| P | Oracle | 24 | 24 | 24 | 24 | 0 | 0 | 0 | 0 | 0 | 0 |

- **H-G stops on sensitivity.** On M0, M2 and Uniform the deficits relative to the threshold were 4, 8 and 15 draws. A clean control record cannot offset those misses. The shifted-label control HR-G failed all positives and exceeded the allowed calls on Flip.
- **Acoustic comparison passes.** A-G exceeded H-G separately on each of the three varying cases under both receivers. P and A-G made the same draw-level decisions here. This is a paired observation on this panel and does not test statistical equivalence.
- **Receiver sensitivity.** Switching the continuation detector changed zero draw-level verdicts in every arm and case. The underlying observation lists differed, as shown below.

[Primary decisions](s41-gates.csv) · [Reference decisions](s41-known-gates.csv) · [Primary details](s41-summary.csv) · [Reference details](s41-known-summary.csv) · [Switches by draw outcome](s41-switch.csv)

### Paired draws

| Receiver | Case | Left | Right | Both | Left only | Right only | Neither |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A | Binary | H-G | A-G | 24 | 0 | 0 | 0 |
| A | Binary | P | A-G | 24 | 0 | 0 | 0 |
| A | M0 | H-G | A-G | 16 | 0 | 8 | 0 |
| A | M0 | P | A-G | 24 | 0 | 0 | 0 |
| A | M2 | H-G | A-G | 12 | 0 | 12 | 0 |
| A | M2 | P | A-G | 24 | 0 | 0 | 0 |
| A | Uniform | H-G | A-G | 5 | 0 | 19 | 0 |
| A | Uniform | P | A-G | 24 | 0 | 0 | 0 |
| P | Binary | H-G | A-G | 24 | 0 | 0 | 0 |
| P | Binary | P | A-G | 24 | 0 | 0 | 0 |
| P | M0 | H-G | A-G | 16 | 0 | 8 | 0 |
| P | M0 | P | A-G | 24 | 0 | 0 | 0 |
| P | M2 | H-G | A-G | 12 | 0 | 12 | 0 |
| P | M2 | P | A-G | 24 | 0 | 0 | 0 |
| P | Uniform | H-G | A-G | 5 | 0 | 19 | 0 |
| P | Uniform | P | A-G | 24 | 0 | 0 | 0 |

[Full paired results, including controls](s41-pairs.csv). A positive success uses all four views together. Control counts describe calls, so lower is better for those rows.

## Where the readouts diverge

Read the first letter as the source of peak times and the second as the source of signs at those exact frames. HH and AA are the original methods, HA and AH are **prefix-only** diagnostic combinations. Entries before the arrows are correct all-view prefixes out of 24. The remaining columns show draws gained / lost for each change.

| Case | HH | HA | AH | AA | HH→HA | HH→AH | AH→AA | HA→AA |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Binary | 24 | 24 | 22 | 24 | 0 / 0 | 0 / 2 | 2 / 0 | 0 / 0 |
| M0 | 16 | 24 | 16 | 24 | 8 / 0 | 2 / 2 | 8 / 0 | 0 / 0 |
| M2 | 12 | 24 | 13 | 24 | 12 / 0 | 4 / 3 | 11 / 0 | 0 / 0 |
| Uniform | 5 | 24 | 3 | 24 | 19 / 0 | 1 / 3 | 21 / 0 | 0 / 0 |

**The planned sign diagnostic passes.** Keeping WhAM peaks and replacing just their signs gave 24 correct prefixes on each varying case, compared with 16, 13 and 3 for the reverse exchange. On Uniform the sign replacement at WhAM peaks corrected 19 failed draws and lost none. No future performance is attributed to HA or AH.

| Case | Path | Correct views / 96 | Missed | Extra | Wrong / matched | Weak wrong / matched | Other wrong / matched |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Binary | HH | 96 | 0 | 8 | 185 / 6404 | — | 185 / 6404 |
| Binary | HA | 96 | 0 | 8 | 0 / 6404 | — | 0 / 6404 |
| Binary | AH | 94 | 0 | 9 | 181 / 6404 | — | 181 / 6404 |
| Binary | AA | 96 | 0 | 9 | 0 / 6404 | — | 0 / 6404 |
| M0 | HH | 85 | 0 | 8 | 411 / 6404 | — | 411 / 6404 |
| M0 | HA | 96 | 0 | 8 | 0 / 6404 | — | 0 / 6404 |
| M0 | AH | 86 | 0 | 9 | 414 / 6404 | — | 414 / 6404 |
| M0 | AA | 96 | 0 | 9 | 0 / 6404 | — | 0 / 6404 |
| M2 | HH | 80 | 0 | 8 | 528 / 6404 | 406 / 1160 | 122 / 5244 |
| M2 | HA | 96 | 0 | 8 | 0 / 6404 | 0 / 1160 | 0 / 5244 |
| M2 | AH | 80 | 0 | 9 | 528 / 6404 | 403 / 1160 | 125 / 5244 |
| M2 | AA | 96 | 0 | 9 | 0 / 6404 | 0 / 1160 | 0 / 5244 |
| Uniform | HH | 55 | 0 | 9 | 782 / 6404 | 653 / 2152 | 129 / 4252 |
| Uniform | HA | 96 | 0 | 9 | 32 / 6404 | 32 / 2152 | 0 / 4252 |
| Uniform | AH | 54 | 0 | 9 | 790 / 6404 | 662 / 2152 | 128 / 4252 |
| Uniform | AA | 96 | 0 | 9 | 34 / 6404 | 34 / 2152 | 0 / 4252 |

Weak means absolute true contrast below .30. In Uniform, 653 of 782 HH sign errors fell in this subset. The residual 32 HA errors were also in this subset. Across the four positive cases every true prefix event had a match. A few extra peaks remained. These counts describe repeated views of the same signals and cannot serve as independent trials.

[Frame and prefix summaries](s41-prefix-summary.csv) · [Paired prefix changes with draw indices](s41-prefix-pairs.csv)

## Continuation measurements

Each of the two noise streams is counted once per draw, without repeating it for the two prefix crops. The table covers [12,20) s. Sign errors use matched events only. [Measurement counts](s41-measurement.csv) include the bridge separately.

| Case | A matched | A missed | A extra | A sign errors | P matched | P missed | P extra | P sign errors |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Binary | 3193 | 1 | 7 | 0 | 3194 | 0 | 7 | 0 |
| M0 | 3193 | 1 | 7 | 0 | 3194 | 0 | 7 | 0 |
| M2 | 3193 | 1 | 7 | 0 | 3194 | 0 | 7 | 0 |
| Uniform | 3193 | 1 | 7 | 18 | 3194 | 0 | 7 | 18 |
| Random | 3193 | 1 | 8 | 19 | 3194 | 0 | 7 | 17 |
| Drift | 3192 | 2 | 8 | 27 | 3194 | 0 | 7 | 21 |
| Wave | 3192 | 2 | 7 | 13 | 3194 | 0 | 7 | 14 |
| Spin | 3192 | 2 | 7 | 9 | 3194 | 0 | 7 | 6 |
| Noise | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Flip | 3192 | 2 | 8 | 0 | 3194 | 0 | 7 | 0 |

### Handoff near 10 seconds

The two-step guard removed all repeated detections assigned to the same true center. Each distinct nearby event was retained. Counts through the penultimate column aggregate all cases and views. The last column counts unique positive draws with a repeat across the four cases.

| Receiver | Readout | Same center | Removed | Distinct removed | Unassigned removed | Same missed | Nearby distinct kept | Positive draws with repeat |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A | H-G | 84 | 84 | 0 | 0 | 0 | 780 | 3 |
| A | HR-G | 84 | 84 | 0 | 0 | 0 | 780 | 3 |
| A | A-G | 85 | 85 | 0 | 0 | 0 | 779 | 3 |
| A | P | 94 | 94 | 0 | 0 | 0 | 770 | 3 |
| P | H-G | 62 | 62 | 0 | 0 | 0 | 802 | 3 |
| P | HR-G | 62 | 62 | 0 | 0 | 0 | 802 | 3 |
| P | A-G | 63 | 63 | 0 | 0 | 0 | 801 | 3 |
| P | P | 72 | 72 | 0 | 0 | 0 | 792 | 3 |

[Primary handoff audit](s41-handoff.csv) · [Reference handoff audit](s41-known-handoff.csv)

### Noise alone

| Receiver | Readout | Noise peaks | Nonempty views | Prefix cutoff draws | Transfer calls |
| --- | ---: | ---: | ---: | ---: | ---: |
| A | H-G | 2 | 2 | 0 | 0 |
| A | HR-G | 2 | 2 | 0 | 0 |
| A | A-G | 0 | 0 | 0 | 0 |
| A | P | 0 | 0 | 0 | 0 |
| P | H-G | 2 | 2 | 0 | 0 |
| P | HR-G | 2 | 2 | 0 | 0 |
| P | A-G | 0 | 0 | 0 | 0 |
| P | P | 0 | 0 | 0 | 0 |

The two H-G peaks across 96 views did not support a prefix rule. Switching receivers reuses these same prefixes. [Noise audit](s41-noise.csv).

## Integrity and stopping

The plan allowed four engineering encodes plus 960 study entries, one GPU hour, 55 CPU minutes for analysis and verification, and 512 MiB of new files. Collection took 501.453 s. There were 864 distinct study inputs and 96 expected Binary/Flip prefix copies, with no exact matches against the checked earlier inventories through S40. These checks do not establish independence from the training of WhAM.

Before scoring, both receiver paths were committed in the [forecast lock](s41-forecast-lock.json). Replay verified all 5,520 training frames, all 960 waveform identities, both sets of 480 continuation lists and the full-spectrum projections (maximum discrepancy below 9.78e−15). Manufactured checks covered 931 score comparisons plus silent receivers. A second calculation checked the 1,920 crossed choices and, on each receiver, 3,840 blind decisions and 240 shared Oracle decisions with all 21 scores. The maximum score discrepancy was 1.43e−13 or less at tolerance 1e−8. Geometric matches, masks, paired summaries, guards and final decisions agreed.

SHA-256 commitments

- [Calibration](s41-calibration.json) `5098f1a61bbd9cc3fab28404599b92746d202878f0a2f1cdf8a291edeeadb3e2`
- Study tracks `6d41fd485f0b58b88abd93f9b3fbd37b5f2e0b3a14869c561d0b90faf92d5265`
- [Forecast lock](s41-forecast-lock.json) `97f436e0140210f48f9e39d1810cc7ffc862320f6490d7f591b0c3d92e66046e`
- [Evaluation ledger](s41-ledger.json) `52e9bd962a3794cb03aa6801768d9ca4476a183bdc05a6cd297c695eff5f0293`

## Reproduction and scope

Preserve the extracted files and run under Python 3.10.10 with NumPy 2.2.6, SciPy 1.15.3 and threadpoolctl 3.6.0. Keep assertions enabled.

```text
python -I -B s41_fit_check.py --portable
python -I -B s41_preflight.py
python -I -B s41_check.py
python -I -B s41_handoff.py
python -I -B s41_diagnostic.py
python -I -B s41_pairs.py
python -I -B s41_weights.py
```

The local bundle includes the fitted acoustic map, calibration spectra and targets, sealed tracks and detailed tables. Full raw training and native waveform replay also require the older S28 files, previous inventories and raw projections. Re-encoding requires local model weights and the S28 environment. These dependencies and waveform files are excluded. An agreement check on the numerical calculation does not establish a performance claim.

The generator uses fixed carriers, a fixed pulse envelope, 80–160 ms spacing and stationary filtered noise. It supplies a known contrast during calibration and a restricted family of group hypotheses at inference. No field recordings or independent assessment material were accessed. Earlier stops and W2 remain in effect. No result here authorizes a claim about natural units or an external evaluation.

The next question is whether a feature useful for grouping can be identified from unlabeled calibration waveforms, without either band-derived response. A new test would need fresh inputs and an orientation convention fixed independently of the test rule.
