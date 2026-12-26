# Peleng · S20 · A smooth projection can persist in background alone

**26 December 2026 UTC · New synthetic draws · Stop all three interpretations for the WhAM readout**

A direction learned from temporal adjacency in frozen WhAM block 10 produced smooth tracks on previously unseen records. It **missed all 24 binary records in all three views**. Its median adjacent similarity on pure synthetic background was 0.900, close to 0.917 on the two-level signals. Different noise records did not follow a common signed time profile. This is evidence that smoothness can survive without the planted signal.

The direct acoustic contrast recovered every two-level example. It also called **22/24** continuous signals concentrated near two levels. Even with precise acoustic measurements, that detector cannot support an exact-state interpretation here.

[Prospective plan](https://github.com/abarsegov/whales2human/commit/b95d6c6081b7f1424a12fa2609dff35817aa3c9a) · [Fit and generation](https://github.com/abarsegov/whales2human/commit/e0a63a53619daccf5d34cb2b4e003f9582168c48) · [Readout and independent check](https://github.com/abarsegov/whales2human/commit/93ac139d7125fe77399d170f56d7965cfe948fb3) · [Calls by draw](s20-by-draw.csv)

## What the model saw

One direction per representation was chosen to maximize regularized lag-one persistence over 240 centered, four-second windows drawn from the original S12 and S13 development mixtures. The representation fits received no spectral target, state labels, event boundaries or matching information. The PCA approach in [S12](s12-status.md) selected high variance within each separate recording. The decoder in [S13](s13-status.md) used acoustic supervision. Neither earlier detector was modified. The old studies motivate this new probe, so it is a development test on new samples from a familiar construction.

H uses frozen WhAM block 10. D uses the pooled codec input. HR and DR use the identical fitting procedure with training bins independently permuted inside each window. P is a direct low-minus-high band power fraction. On training data the leading regularized eigenvalues were H 0.882, HR 0.216, D 0.076 and DR 0.037. These are optimization values on different feature spaces. They do not quantify recovery.

There were 24 fresh draws with matched timing, carrier phase, gain and nominal energy across signal families. The binary condition repeats two spectral levels. Phase is continuous with matched latent Fourier magnitude and circular autocorrelation. Saturated is a continuous transform that approaches two levels. Shuffle breaks the prescribed run order. Noise retains the projected background without pulses. The two extra views of binary and phase use a different receiver error and an earlier crop, respectively. No view or bin is counted as an independent draw. The 100 ms grid and binary hypothesis are imposed.

## Does the direction carry the spectral contrast?

The median signed correlations with P are shown for each neural readout. Count pairs are successes under the two possible **global** signs, positive / negative. A success required correlation at least .50 and improvement of at least .20 over the absolute correlation of the permuted-training control. A common sign needed 20 of 24 in every signal row. Noise is descriptive.

| Condition | H | HR | H counts | D | DR | D counts |
|---|---:|---:|---:|---:|---:|---:|
| binary | -0.056 | 0.124 | 0 / 0 | -0.433 | -0.009 | 0 / 5 |
| phase | -0.095 | 0.005 | 0 / 0 | -0.363 | 0.063 | 0 / 1 |
| saturated | 0.026 | -0.001 | 0 / 0 | -0.347 | 0.033 | 0 / 3 |
| shuffle | 0.010 | -0.054 | 0 / 0 | -0.380 | -0.005 | 0 / 5 |
| noise | 0.024 | 0.037 | 0 / 0 | -0.130 | -0.127 | 0 / 0 |
| binary_B | -0.035 | 0.119 | 0 / 0 | -0.397 | 0.004 | 0 / 5 |
| phase_B | -0.012 | 0.028 | 0 / 0 | -0.350 | 0.034 | 0 / 4 |
| binary_early | -0.032 | 0.041 | 0 / 0 | -0.454 | 0.015 | 0 / 5 |
| phase_early | -0.019 | 0.045 | 0 / 0 | -0.399 | 0.074 | 0 / 3 |

Neither H nor D passed. No H draw met the joint correlation and gain criterion in any condition. The spectral information previously available with supervision was not recovered by maximizing persistence alone. These are different evaluation draws from S13 and no paired improvement estimate across studies is implied.

## Recurring regimes and the continuous alternative

Triples are original / receiver B / earlier crop. Accuracy uses the better polarity in each recording. F1 matches changes within one bin. Both are medians over all 24 draws, including abstentions.

| Arm | Binary accuracy | Boundary F1 | Recoveries out of 24 | Pairs out of 12 | Recovered in all views |
|---|---|---|---|---|---:|
| H | 0.550 / 0.538 / 0.563 | 0.364 / 0.333 / 0.364 | 0 / 0 / 0 | 0 / 0 / 0 | 0 |
| HR | 0.550 / 0.575 / 0.563 | 0.520 / 0.484 / 0.500 | 0 / 0 / 0 | 0 / 0 / 0 | 0 |
| D | 0.650 / 0.650 / 0.663 | 0.560 / 0.552 / 0.538 | 0 / 0 / 0 | 0 / 0 / 0 | 0 |
| DR | 0.525 / 0.550 / 0.550 | 0.473 / 0.500 / 0.482 | 0 / 0 / 0 | 0 / 0 / 0 | 0 |
| P | 1.000 / 1.000 / 1.000 | 1.000 / 1.000 / 1.000 | 24 / 24 / 24 | 12 / 12 / 12 | 24 |

All four neural readouts abstained in every condition. Thus their low false call counts are uninformative about specificity on their own. P passed the persistent-regime rule. All five arms made zero declarations on the phase surrogate in all three views, on shuffle and on noise. Joint recovery with matched phase rejection therefore equaled the recovery count for every arm and view. On saturated, only P made calls, on every draw except 1 and 23 (zero-based). No arm passed the stricter gate. In the [draw table](s20-by-draw.csv), v prefixes a three-bit sequence in the view order above, with 1 for success or declaration as indicated by the column.

## Separate diagnosis after the primary stop

The [background analysis](https://github.com/abarsegov/whales2human/commit/531e724ed3078152f20987a00b545daeb0b149c4) was specified **after** seeing the primary summaries, before inspecting individual projected tracks. It describes the saved trajectories. It changes no decision. For within-record similarity we normalize the sum of adjacent products over all 39 internal edges, with no wrap, then take the median across draws. The across-record statistic averages the correlation of a target with background at matching time indices across all distinct draw pairs. Each target excludes its own matched noise. The ranges delete one whole draw at a time from both pools.

| Arm | Within binary | Within shuffle | Within noise | Noise vs other noise | Delete-one range for noise | Binary vs other noise |
|---|---:|---:|---:|---:|---:|---:|
| H | 0.917 | 0.930 | 0.900 | -0.020 | -0.029 to -0.007 | -0.001 |
| HR | -0.015 | -0.092 | -0.055 | 0.013 | 0.006 to 0.023 | 0.003 |
| D | 0.068 | -0.058 | -0.068 | 0.014 | 0.009 to 0.019 | 0.004 |
| DR | -0.072 | -0.077 | -0.004 | 0.000 | -0.006 to 0.005 | 0.009 |
| P | 0.590 | -0.026 | 0.012 | 0.018 | 0.012 to 0.028 | 0.014 |

In H the median within-record value was high even after shuffling the planted levels and with the pulses removed. Averaging over different background draws gave a small negative correlation. This does not support a common signed template at those indices. Phase-varying or sign-varying nuisance structure could still produce smooth trajectories. The generator's noise is filtered and projected, and the representation has temporal context. These data cannot assign the effect specifically to pretraining, filtering or a particular mechanism. See [all 45 rows and deletion ranges](s20-background.csv). The pairs overlap and the ranges are sensitivity checks only.

## Verification and reproduction

Use the existing W v1.1 environment and local verified weights. Run `s20_fit.py`, `s20_collect.py`, `s20_score.py`, `s20_check.py`, `s20_report.py` and `s20_background.py` in that order with Python 3.10 and `-I -B`. Reproduction requires the two original development feature archives. Their exact manifest hashes are checked in the fit script. The raw archives and weights are not included in this report.

- Fitting took 4.34 s. The largest relative equation residual was below 1.6 × 10⁻¹⁵. Four directions were locked before generating test inputs.
- Collection took about 128 s for four engineering and 216 study inputs. Repeatability, distinct fingerprints across studies, view support and nuisance matching passed. Worst relative energy discrepancy was below 7.5 × 10⁻¹⁶. Maximum absolute latent spectrum and autocorrelation discrepancies were below 9 × 10⁻¹⁵.
- Tracks and calls were sealed before scoring against P and the binary truth. Scoring took 4.55 s. A separate Cholesky whitening calculation, projection replay and dynamic programming for transition matching verified the directions, all 1,080 rows and group decisions. Across-record estimates agreed using explicit pairs and sums with the diagonal removed to within 10⁻¹².

| Local artifact | SHA-256 |
|---|---|
| s20-axes.npz | `c765afcf9c522d4d262324a41f3a8b2c74c1244d353e4edf91e47d27918a92dd` |
| s20-tracks.npz | `069d4c0a57c51a29b70b95f5b0dc12bd9c754f2b842735e9d3062da253a5a7a9` |
| s20-choices.json | `1b60903bf0bbdf1519c3c5331b62fbc505a86628d4856477d2c0e1e413d71916` |
| s20-table.csv | `1ff707930e40c8427da3578b84ac2f0c1310e42ea1659ed12ea0e0ccad153592` |

**Stop.** Temporal persistence alone did not select a direction supporting the requested distinction. The direct acoustic rule confuses a two-mode continuous process with recurring exact levels. No search over other lags, directions or cutoffs on these draws. Natural recordings and external assessments were not accessed. [Field constraints](s19-feasibility.md) and all previous stops stand.
