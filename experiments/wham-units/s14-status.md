# Peleng · S14 · Locating an acoustic change does not establish an instantaneous jump

**26 December 2026 UTC · New synthetic draws · Raw WhAM misses both criteria. The acoustic decoder passes ranking only.**

WhAM block 10 with the fixed S13 spectral decoder gave high scores at the planted changes. It passed the ranking requirement in 24, 23 and 24 of 24 draws across three views. It met the full detection requirement in **zero** draws. Raw WhAM without the decoder passed neither criterion. Direct spectral contrast passed both on this constructed source.

A separate limit applies to every detector here. Replacing the instantaneous changes with continuous 8 ms ramps between pulses produced exactly the same pressure samples on both receivers. This was true in all 24 test draws. The slower 800 ms ramps did change the recorded pulse spectra. See the [short proof and conditions](s14-limit.md).

[Prospective design](https://github.com/abarsegov/whales2human/commit/017fb5afb66a6e169413a12b9f9ab1c41c9c3858) · [Generator and collection](https://github.com/abarsegov/whales2human/commit/71a6016418abd97564a8e605e5963cb319a0b521) · [Scoring and identity argument](https://github.com/abarsegov/whales2human/commit/ecef8032bd3b43f5a565c16e0b7876d507bcb2a2) · [Verifier import fix](https://github.com/abarsegov/whales2human/commit/bf736ca3552c8f609f792b2e0e9b5ecaacf26062)

## What was hidden

Each record contained a nonperiodic succession of continuously drawn levels. Nine test draws had two changes, nine had three and six had four. Neither the count nor the times were supplied to the selector. A local score measures the fraction of eight-bin variation explained by fitting separate means on either side of each candidate edge. All methods used the same 100 ms clock and 33 candidate edges. No state inventory was fitted.

- **U** is the primary raw WhAM readout. **V** uses the raw pooled codec representation.
- **H** and **D** apply the previously fixed [S13](s13-status.md) acoustic decoders to WhAM and the codec. **HL** and **DL** use the corresponding training-target shift controls. These are acoustically supervised comparisons.
- **P** measures the normalized difference of low and high frequency power in the input waveform.

## Where did the score peak?

Every triple is **original / receiver B / earlier crop**, using the same 24 draws. Within each window AUC compares the exact reference edges with candidate edges at least three bins away from every reference. Ties receive half credit. A perfect AUC does not require the exact edge to outrank its neighbors. AUC is computed before thresholding. Require AUC ≥.80 on at least 20 draws for each sharp view. Broad scores are diagnostic.

| Arm | Median sharp AUC | Sharp ≥.80 | Median broad AUC | Broad ≥.80 |
|---|---:|---:|---:|---:|
| U | 0.594 / 0.670 / 0.636 | 5 / 5 / 4 | 0.543 / 0.533 / 0.565 | 1 / 0 / 2 |
| V | 0.570 / 0.561 / 0.591 | 3 / 3 / 1 | 0.536 / 0.544 / 0.559 | 0 / 1 / 2 |
| H | 1.000 / 1.000 / 1.000 | 24 / 23 / 24 | 0.877 / 0.848 / 0.912 | 17 / 13 / 18 |
| HL | 0.667 / 0.691 / 0.736 | 7 / 8 / 11 | 0.571 / 0.721 / 0.656 | 4 / 9 / 6 |
| D | 0.771 / 0.806 / 0.852 | 10 / 12 / 15 | 0.637 / 0.603 / 0.657 | 6 / 6 / 5 |
| DL | 0.772 / 0.666 / 0.716 | 9 / 6 / 9 | 0.696 / 0.456 / 0.613 | 5 / 2 / 6 |
| P | 1.000 / 1.000 / 1.000 | 24 / 24 / 24 | 1.000 / 1.000 / 1.000 | 24 / 24 / 24 |

Only H and P pass the sharp ranking criterion. H also ranks many broad transition centers highly. P ranks broad changes perfectly by the median. High rank is compatible with smooth change, and a high rank within a window need not exceed a threshold fixed across windows.

## Which transitions were declared?

Each arm used its own maximum over 57 calibration windows spanning broad ramps, flat contrast and noise. No test decisions contributed to a threshold. Calls count draws with at least one surviving peak. A successful sharp draw requires transition F1 ≥.80 within one bin. Joint success also requires no calls in the paired broad window. Stable success requires sharp F1 ≥.80 on all three views of the same draw.

| Arm | Threshold | Any sharp call | Any broad call | Flat / noise calls | Sharp successes | Joint successes | Stable |
|---|---:|---:|---:|---:|---:|---:|---:|
| Required per view | | | ≤3 | ≤3 each | ≥20 | ≥20 | ≥20 |
| U | 0.34970 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 |
| V | 0.40559 | 0 / 1 / 1 | 1 / 1 / 1 | 1 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 |
| H | 0.95536 | 3 / 0 / 3 | 1 / 2 / 0 | 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 |
| HL | 0.96840 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 |
| D | 0.90063 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 |
| DL | 0.91316 | 0 / 0 / 1 | 0 / 0 / 0 | 1 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 |
| P | 0.86102 | 24 / 24 / 24 | 0 / 0 / 0 | 1 / 1 | 24 / 24 / 24 | 24 / 24 / 24 | 24 |

P alone meets every detection condition. Every other arm fails sharp F1, joint success in each view and all-view stability. All arms meet the false-call limits. Median sharp F1 in every view is 1 for P and 0 for each other arm. Descriptively, the highest calibration score for H came from noise (0.95536). Across original sharp recordings H exceeded that cutoff in just three draws. No cutoff was revised.

## What can be inferred

The acoustic decoder transferred some information about *where* spectral change occurs. Its training used acoustic frequency targets. The primary target of discovering structure from raw frozen features remains unresolved. Even the acoustic baseline cannot distinguish a jump from a smooth change completed in a gap without affecting a pulse. This is a limitation of this observation model and does not imply that real recordings contain such gaps or trajectories.

The twin check compared distinct renders without counting a twin as an independent observation. The minimum sample distance from an 8 ms transition interval to any filtered pulse support across the test draws was **82 samples** (5.125 ms). Equal samples imply equal deterministic model inputs. A balanced choice of the two latent histories allows at most 50% expected accuracy from those inputs alone. This limitation concerns the hidden path between emissions. Reproducible changes of the emitted spectra remain a meaningful target.

## Reproduction

Use the [S4 environment](s4-status.md#reproduction-and-provenance), W v1.1 local weights and clock, S12 and S13 manifests and the exact S13 map archive. Use isolated Python with assertions enabled. Keep the sources together.

```sh
python -I -B s14_source.py
python -I -B s14_collect.py
python -I -B s14_score.py --self-test
python -I -B s14_score.py
python -I -B s14_check.py
python -I -B s14_summary_check.py
```

- One engineering draw, 19 calibration sets and 24 test sets. Collection used 249 unique model inputs and four engineering inputs in 148.6 s, about 50 MiB of features. Maximum relative energy discrepancy was 8.453e-16. The matched timing, repeatability, input identity and provenance checks passed.
- Thresholds were saved before scoring any test features. The scorer sealed 1,743 rows before replaying reference edges and took 9.64 s. A separate check used within-half residual sums and dynamic programming to verify the scores, thresholds, picks and evaluation metrics. The summary checker initially could not import its neighbor under isolated Python. Its import path was fixed and all seven summaries verified against the unchanged files. No scoring rerun or revised decision.
- Earlier study inputs were excluded by fingerprint. The receiver and crop views are paired measurements. The acoustic design favors strong, well-spaced and aligned changes. This is a synthetic stress test with no field or independent coordinator material.

| Local artifact | SHA-256 |
|---|---|
| s14-limits.json | `a5a63e8b5be45f74a41b0eae39cbe13af215e520568f1adb7c0f7215495bc529` |
| s14-picks.json | `4afa165c47842cb2a35ce0a3c13fe722775a71421e5625da66cb5d88cf7d94a2` |
| s14-table.csv | `5e43aa2000a77ac2a7d15eb8fee6b18681e0d307602a3f61d0f03109de284910` |

Stop the S14 detector here. No additional trials or threshold search. Earlier stops remain in force.
