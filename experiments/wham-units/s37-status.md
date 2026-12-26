# Peleng · S37 · Forecasting the continuation rejects a recurrent oscillator on a stopped panel

**26 December 2026 UTC · Numerical stop · Retrospective diagnostics only**

**Do not count this as confirmation.** The frozen test required stopping on a disagreement between numerical implementations. The original FFT update and an independent transition matrix differed by more than 1e−8 in 136 of 4,080 Wave log scores, with a maximum discrepancy of 7.35e−8. Wave here names a predictor applied to every case. The discrepancy was not confined to oscillator inputs. The other 20 score columns agreed within 7e−14. The original [plan](s37-plan.md), thresholds, files and failed check remain unchanged.

The descriptive result suggests a useful distinction. A group selected on an early recording can be tested against **different boundaries and continuous phase on the same later observations**. The frozen WhAM readout H-G had no transfer declarations in any of the six negative series on this particular panel. Its sensitivity was insufficient on three of the four positive series. Direct measurement of the two known bands was stronger. The follow-up [numerical audit](s37-numerical-stop.md) cannot restore the prospective status of this panel.

[Plan](https://github.com/abarsegov/whales2human/commit/9b9c7f5c721a7808285c9ee41bb29901e32a14d9) · [Input and capture](https://github.com/abarsegov/whales2human/commit/8e8b2e1bf8fa1295cdc97bb35d9594f1892d26e7) · [Locked computation](https://github.com/abarsegov/whales2human/commit/22efa96b154f4f76dac511fd1ad8387f96622a63) · [Independent checks](https://github.com/abarsegov/whales2human/commit/89f2462b556bba5e41266fb34f4be5d32b655c43) · [Stop and diagnostic protocol](https://github.com/abarsegov/whales2human/commit/4527cf980866475e5e35e6b2f371d82d233f9868)  
[Detailed summaries](s37-summary.csv) · [Recorded gate counts before the integrity stop](s37-gates.csv)

## What was predicted

The two carrier energies supply a signed acoustic contrast. The unknown rule fixes the product of three consecutive signs in each non-overlapping group. The detector receives no event or group boundaries. It selects a width from 2, 3 and 4, a start offset, and a product orientation, using the lowest transition-conditional tail from the [S36 search](s36-plan.md). The former 1/180 cutoff is retained as a comparator. No transfer decision is made from that cutoff.

The 21 s synthetic source gives two receiver variants, each with two crop origins. One frozen 10 s WhAM pass per distinct prefix ends by 11 s. Only peak positions centered in [2,10) s enter the candidate search. All 3,840 blind candidates or abstentions were locked before reading continuing acoustic observations. The same receiver's observed impulses from [10,12) s carry forward the ordinal and sign history. This bridge partly overlaps the input and earns no score. Evaluation covers [12,20) s, with no WhAM call on the evaluation waveform.

In the continuation, the four blind methods all use a common local spectral detector. The result concerns **prediction of sign given an event in order**. It does not test timing prediction or a pure end-to-end WhAM predictor. For each closing position the proposed rule assigns probability .90 to the sign implied by its preceding signs and orientation. It assigns .50 at other positions. Transfer requires at least 48 scored marks and a sequence likelihood ratio of at least 100 against each of 20 alternatives. These comprise the other 17 width, offset and orientation combinations, fair signs, persistence, and a noisy rotating latent phase approximated on 192 bins. No candidate reselection or phase reset is allowed.

## Recorded outcomes

Each column is out of **24 independent draws**. Within a draw the four recordings are dependent. For positives (first four columns), all four must declare with the correct orientation and group F1 ≥ .90 on both intervals. For controls, any declaration counts against the method. The intended thresholds are ≥20 in each positive and ≤3 in each control. Oracle has one list per case and draw. The numbers below are retained for diagnosis even though the overall numerical stop overrides all recorded gate flags.

| Readout | Binary | M0 | M2 | Uniform | Random | Drift | Wave | Spin | Noise | Flip |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| H-G | 23 | 14 | 14 | 7 | 0 | 0 | 0 | 0 | 0 | 0 |
| HR-G | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 6 |
| D-G | 3 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| P | 23 | 23 | 23 | 23 | 0 | 0 | 0 | 0 | 0 | 0 |
| Oracle | 23 | 23 | 23 | 23 | 0 | 0 | 0 | 0 | 0 | 0 |

H-G reads a frozen regression of block 10. HR-G uses shifted training targets at H-G peaks. D-G reads the codec. P measures the known bands directly. Oracle knows only event times and signs, without groupings. Binary has constant magnitude. M0 and M2 match mean absolute contrast and mean squared contrast, changing weak-event count from zero to two per complete shuffled set of ten. Uniform has continuously varying absolute contrast with a discrete sign rule.

### Where positive examples were lost

| H-G case | Prefix calls on all views | Correct prefix | Correct both | Transfer on all | Correct transfers | Correct views /96 |
|---|---:|---:|---:|---:|---:|---:|
| Binary | 18 | 24 | 24 | 23 | 23 | 92 |
| M0 | 2 | 14 | 14 | 14 | 14 | 79 |
| M2 | 1 | 14 | 14 | 14 | 14 | 79 |
| Uniform | 0 | 7 | 7 | 7 | 7 | 67 |

The first column uses the old prefix threshold regardless of which rule won. The second requires the correct partition and orientation regardless of the old threshold. These two counts are not nested. Most losses were already present at candidate selection. In M0, M2 and Uniform only 14, 14 and 7 draws respectively had a jointly correct candidate. Each of those draws also met the transfer threshold and alignment criterion. A single exceptional draw (zero-based index 21) accounts for all post-alignment misses across H-G, P and Oracle. Even with true signs its nearest competing partition left a log advantage of 3.527, below log(100) ≈ 4.605. Its advantage over the oscillator was 61.24. Do not count cases sharing the same sign sequence as independent replications.

### Controls

| Case | H-G prefix → transfer | P prefix → transfer | Oracle prefix → transfer |
|---|---:|---:|---:|
| Random | 0 → 0 | 0 → 0 | 0 → 0 |
| Drift | 4 → 0 | 0 → 0 | 0 → 0 |
| Wave | 6 → 0 | 5 → 0 | 5 → 0 |
| Spin | 11 → 0 | 24 → 0 | 24 → 0 |
| Noise | 0 → 0 | 0 → 0 | 0 → 0 |
| Flip | 24 → 0 | 24 → 0 | 24 → 0 |

These are any-view calls on the **same new draws**. Wave has random phase innovations around a 2π/3 advance per impulse. Spin is a pure rotation. In Spin, 74 of 96 H-G views beat fair signs by the required factor. None beat the best phase shift by that amount and none beat the phase model. This illustrates why evidence against independent signs alone cannot identify a boundary. The continuous phase competitor is deliberately matched to this simulation. Its behavior cannot establish specificity against all continuous processes.

Flip has a real rule, with the opposite orientation after 11.5 s. It shares its full encoder inputs with Binary, and their prefix decisions were identical. A transfer call on Flip would be incorrect for continuation of the original rule. Seven HR-G views across six draws predicted the later orientation from an incorrect prefix fit. This explains why a predictive advantage alone is insufficient when the initial candidate is wrong. Noise yielded no H-G prefix candidate. It gives no evidence about competitive forecasting conditional on an available candidate.

## H-G forecast margins

Medians over views with a candidate, in natural log units. Positive numbers favor the selected partition. Shift considers other offsets at the selected width with either orientation. Partition includes all 17 other discrete predictors. The overall margin compares with all 20 rivals. Joint outcomes use per-view thresholds, not these medians.

| Case | Candidates /96 | Fair | Shift | Wave | Partition | Overall | Declared views |
|---|---:|---:|---:|---:|---:|---:|---:|
| Binary | 96 | 12.93 | 19.48 | 69.93 | 13.93 | 12.93 | 92 |
| M0 | 96 | 12.93 | 19.19 | 67.53 | 13.93 | 12.93 | 79 |
| M2 | 96 | 12.93 | 18.17 | 67.53 | 13.93 | 12.93 | 79 |
| Uniform | 96 | 12.93 | 17.87 | 61.35 | 12.32 | 12.32 | 67 |
| Random | 96 | -11.24 | -6.00 | 42.60 | -8.50 | -11.24 | 0 |
| Drift | 96 | -0.99 | -4.10 | 61.03 | -10.29 | -17.23 | 0 |
| Wave | 96 | -7.43 | -3.30 | -39.91 | -8.19 | -39.91 | 0 |
| Spin | 96 | 12.93 | 0.00 | -29.18 | 0.00 | -29.18 | 0 |
| Noise | 0 | — | — | — | — | — | 0 |
| Flip | 96 | -35.41 | -29.15 | 19.51 | -48.34 | -48.34 | 0 |

## Measurement and integrity

The capture took 497.8 seconds. All 96 reused inputs were the planned Binary and Flip pairs. The remaining 864 were unique against each other and the checked prior synthetic inventory. Repeated engineering encodes and native pooling agreed. Independent replay recovered 5,520 training reference frames, all 960 prefix entries, receiver waveforms, clocks and all 480 continuation lists. Two receiver lists per draw are shared across crop origins. In each non-noise case the bridge missed 3 of 790 event observations and the scored interval had 3 extras with all 3,212 events matched. The latter had two wrong signs on Drift, three on Wave and none elsewhere. These are descriptive counts, with shared timings across cases.

### What the numerical audit established

The original [decision checker](s37_check.py) stopped in [the independent probability comparison](s37_forecast_check.py). [The separate audit](s37_audit.py) reproduced all 136 discrepant rows, computed a linear convolution followed by nonnegative circular folding on the identical grid, and compared it with the explicit transition matrix. This removes the FFT from the update without changing a probability parameter. The maximum absolute difference between those two calculations was **8.53e−14**, within the original tolerance. No indicator of beating Wave, exceeding the overall margin or transferring changed. All 4,080 discrete decisions, prefix integer counts and geometric checks agreed. The original summaries were verified against the original rows. No stored score was overwritten.

The local archive includes the stopped result tables and an executable numerical audit. Use Python 3.10, NumPy, SciPy and threadpoolctl. Run `python -I -B s37_audit.py` in the extracted directory. The audit reports the numerical stop. The original checker is retained to reproduce the discrepancy. Its failure is expected in the original environment. Neither command requires model weights or recordings. The separate full acoustic replay and encoder capture need the earlier local environment. The original forecast and result tables use case-sensitive n (prefix block count) and N (scored marks). The archive adds a case-insensitive-friendly copy of the result table with descriptive column names.

| Artifact | SHA-256 |
|---|---|
| s37-seal.json | `6c10c94aaeb6428a90e079a4a3d7e530866c01a8fce3138035f7a1a022c0a58e` |
| s37-tracks.npz | `5af56fcb2bcb587c6919a5ec0f65021c2b2803ab3f04fb4629730f1fd256148e` |
| s37-proposed.json | `8d7e060f0c429a9ddc4898d21554ad0057e3976ffe3ae25f7d46b0830c04adf4` |
| s37-forecast-lock.json | `0a4783a1f9f94bf964d93e9152b46846326aa475dab5947f837ba93fa79f97a1` |
| s37-ledger.json | `f76c1cca914bd12820af2fc707fc8c988b0c1770108b1455d55f563b788d0a6c` |
| s37-truth.csv | `7ee755f9b2ee774ed92d88e9310737d0e4908660b04ddfc2d7011fd61c8f356a` |
| s37-results.csv | `03555c571ab1732adbac09d2af886400f6e8c447e71019790a82bb02aa7f24d9` |
| s37-quality.csv | `6123f65805b1d250e46a6505faf2011b620fcb1b0c59538ba4947a799f6b3127` |
| s37-summary.csv | `9de0dae97c527ca5eba09a840ad27e8381104e7fc3343d8c94a4e3c9e9e20a81` |
| s37-gates.csv | `495a517ddb1b85b682d2d888943334a672911d467f20136fa9ec04a24b754ea4` |

**Decision.** S37 remains stopped. The unchanged decision counts are diagnostic. They suggest a fresh replication using nonnegative convolution with the independent matrix verifier, without changing the margin, thresholds or readout. No further selection on these recordings. All earlier stops remain. No natural recording or external assessment material was used. The general question for sperm whales remains open.
