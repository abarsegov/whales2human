# Peleng · Can a stable boundary distinguish a unit from a smooth change?

**26 December 2026 UTC · W v1.1 synthetic discrimination · @abarsegov**

**No for the frozen waveform diagnostic.** The tenth WhAM block recovered the imposed frequency switches. It also produced repeatable boundaries during a continuously varying tone with no switches. That counterexample fails the prespecified separation criterion. The pre-transformer codec already recovered the planted states. This suite gives no evidence that a transformer is necessary to recover them.

**The downstream decision rule did separate the three engineered feature cases.** The decisive check was the forecast under added noise. Those inputs were generated directly in feature space. Combining the two experiments would overstate what was tested. In particular there is no demonstration that the full forecasting rule can tell the three causes apart when its inputs come from WhAM.

[Protocol and decision criteria](unit-plan.md) · [Shared clock](clock-v1.1.md) · [Reproduction](#reproduction-and-scope-limits)

## S2 · What the actual frozen model did

Each family used three clean synthetic windows to fit its maps and three fresh windows to test them. Each test interior lasted four seconds. The 46 input passes comprise nine clean calibration windows, nine clean test windows with three perturbations each and one changed-future repeat. These are repeated views of **nine** test examples. No waveform came from an archive. The repeat produced byte-identical acoustic, codec and midpoint features and identical assignments.

H is the tenth WhAM block. D is the matching set of pre-transformer codec latents. A contains the eight acoustic features. The adjusted Rand index (ARI) compares the full partition with the planted state IDs up to a permutation. Boundary F1 allows one 100 ms bin of error. Neither truth metric applies to a smooth sweep or to noise.

| Representation on the switched tone | ARI | Median boundary F1 | Median changes | All stability gates | Recovery |
|---|---:|---:|---:|---|---|
| H | 0.977 | 1.000 | 8 | Pass | Yes |
| D | 1.000 | 1.000 | 7 | Pass | Yes |
| A | 0.575 | 0.636 | 16 | Fail | No |

The median F1 hides extra cuts in one H example. Planted counts were 7, 7 and 8. WhAM produced 11, 7 and 8. The smooth sweep produced 12, 13 and 13 despite having no discrete changes.

For H, each cell lists median boundary F1, median excess F1 over 20 circular shifts and median fixed-label agreement, in that order. All three must reach 0.60, 0.15 and 0.60 respectively for every perturbation. The same learned IDs are reused, without searching for a favorable label permutation.

| Generator | Earlier crop | Other receiver | Added noise +6 dB | Stability |
|---|---|---|---|---|
| Switched tone | 0.933 / 0.393 / 0.975 | 1.000 / 0.443 / 1.000 | 1.000 / 0.425 / 0.975 | Pass |
| Smooth sweep | 1.000 / 0.242 / 0.950 | 1.000 / 0.223 / 0.975 | 1.000 / 0.250 / 0.825 | Pass |
| Noise | 0.923 / 0.008 / 0.150 | 0.943 / 0.000 / 0.425 | 0.935 / 0.000 / 0.350 | Fail |

In the noise windows H changed state 34, 30 and 37 times out of 39 possible gaps. The superficially high F1 did not survive the shift and agreement checks. The smooth trajectory did survive them. D passed stability only for the switched tone, while A passed for none. That pattern describes these nine held-out synthetic examples. It does not rank representations in general.

| Generator | H changes in each window | D changes in each window | A changes in each window |
|---|---|---|---|
| Switched tone | 11, 7, 8 | 7, 7, 8 | 16, 15, 17 |
| Smooth sweep | 12, 13, 13 | 12, 12, 14 | 18, 19, 13 |
| Noise | 34, 30, 37 | 36, 36, 31 | 31, 33, 33 |

## S1 · Software checks and the trap in raw boundary agreement

All specified software fixtures passed. Eight one-hot runs were recovered up to permutation (ARI 1). As intended, centered rank seven was refused by the eight-coordinate PCA. The direct Lloyd test bypassed that step. Identical and two-bin displaced boundaries scored 1 and 0 respectively. One hundred random comparisons agreed between the counting algorithm and the exact one-to-one matcher. The copy screen linked the exact, gain-scaled, off-grid cropped and inverted scaled crop variants and left an independent record unlinked. This small fixture cannot certify provenance.

| Forty-bin fixture | Changes in first series | Boundary F1 | Mean after gap shifts | Excess | Exact label agreement |
|---|---:|---:|---:|---:|---:|
| Eight runs, same copy | 7 | 1.000 | 0.543 | 0.457 | 1.000 |
| Smooth circle, same copy | 7 | 1.000 | 0.543 | 0.457 | 1.000 |
| White noise, same copy | 32 | 1.000 | 0.963 | 0.038 | 1.000 |
| Two independent noises | 32 | 0.955 | 0.955 | ≈0 | 0.175 |

Dense cuts make nearby matches common even by chance. The smooth circle also cuts reproducibly. With u between zero and one, interpolate successive vectors a and b by `a + (3u²−2u³)(b−a) + u²(1−u)²` with the scalar bump added to each coordinate. This has a continuous first derivative at the joins and exactly the same endpoint samples as the step sequence. This witness concerns finite samples. It does not assert that an arbitrary acoustic waveform can produce those exact WhAM vectors.

## S3 · Do the frozen forecast rules make different decisions?

**Yes for the three predeclared feature generators.** S3 starts *after* readout. Its H arrays were generated, not extracted by WhAM. The acoustic and codec arrays were independent nuisances, a deliberately favorable test of H. Structured cases shared the same smooth target function. The nominal receiver and hardware conditions were simulations. None of these counts estimates field accuracy.

C adds continuous summaries to acoustic and codec comparisons. Q must improve on those comparisons, continuous and nonlinear probes and soft assignments. Each number below is a median reduction in mean squared error relative to the best prespecified comparator within each component. Negative values mean worse forecasts. Votes count gains strictly above 2%. All perturbation, recurrence and negative controls are applied before advancement.

| Generator | C clean, votes / 16 | Q clean, votes / 16 | C with added noise | Q with added noise | Advanced |
|---|---:|---:|---:|---:|---|
| Eight states | +71.23%, 16 | +24.23%, 16 | −149.36% | +21.93% | Q |
| Smooth motion | +50.72%, 16 | +9.65%, 16 | +41.12% | −216.83% | C |
| Noise | −218.59%, 0 | −137.98%, 0 | −294.41% | −170.55% | Neither |

The smooth trajectory passed recurrence and the three stability gates. Q even improved the clean forecast in all 16 groups. Its gain became negative under the fixed +6 dB feature perturbation. This single gate stopped a false unit call. On discrete input the same gate stopped C. The two controls show why a clean forecast gain or a stable partition on its own is insufficient. For the null, both contrasts also failed the clean gain, RMS-half and paired-control checks. The null Q failed transition stability and the required excess over background.

| Generator | Fresh simulation | Wins | Median gain | Ordered gains 7–18 | Rotated target | Background |
|---|---|---:|---:|---:|---:|---:|
| Eight states | Q | 24/24 | +14.76% | +13.94% to +15.61% | −97.39% | −54.33% |
| Smooth motion | C | 24/24 | +47.99% | +42.70% to +52.77% | −115.89% | −6.61% |
| Noise | Stopped at development | — | — | — | — | — |

Both advancing contrasts had positive median gains in both synthetic strata, the two RMS halves and every perturbation. Every one-component deletion kept 23 wins out of 23. Discrete Q recovered the planted partition and boundaries with median ARI and F1 of 1 on both stages. All eight state IDs met recurrence on the new simulation. A separate arithmetic check from the local component losses agreed for 864 contrast-by-view gains across 96 components. No invalid fitted map occurred. This synthetic harness stops on invalid hidden maps and has not established the separate C-only fallback needed for such cases in any future field implementation.

## Reproduction and scope limits

[Prespecified design](https://github.com/abarsegov/whales2human/blob/7f1eadaf541e6c0c8d2cc2a443e6ec5afbe9c867/experiments/wham-units/unit-plan.md) · [S1 and shared software](https://github.com/abarsegov/whales2human/commit/ff3933d5c9aa1136079e78ff5cf4ed9e4f7553d3) · [S2 waveform code](https://github.com/abarsegov/whales2human/commit/1b4b324578e9e1bfdcd3072a26b80645c8d9b8a6) · [S3 decision code](https://github.com/abarsegov/whales2human/commit/1d19f323d4792a1a1b7729f632a51190be35afd0). The design preceded any runs. Each executable and its replay command were committed before that stage. S2 and S3 ran concurrently. There was no retuning, replacement seed, extra layer or field evaluation.

Use the private [W3 environment and staged sources](synthetic-check.md#reproduce-offline) and [W v1.1 adapter layout](clock-status.md#replay-boundary). Copy `clock_check.py` and the five unit scripts below into that same scratch directory. Keep the prior pinned files unchanged. Use the following additional wheels and run from the scratch directory. Only S2 requires the two previously verified local model files.

```sh
python -m pip install --only-binary=:all: scikit-learn==1.7.2 joblib==1.5.2 threadpoolctl==3.6.0
python -I -B unit_checks.py
python -I -B unit_waves.py
python -I -B unit_decision.py
```

Inspect `unit-checks.json`, `unit-waves.json`, `unit-decision.json` and the local `ledger-*.json` files. Zero exit means a completed test, including a possible negative result. Keep ledgers, digests of representations and all weights local. On this host joblib reported that physical core counting was unavailable and fell back to logical cores. Numerical probe thread limits were set explicitly. The upstream weight normalization deprecation warning persisted.

| Script | SHA-256 of UTF-8 text with LF endings |
|---|---|
| [unit_checks.py](unit_checks.py) | `884132eeb251c5a1327e0deab62ecb5046cd6f65616f527e0aec1dd32585b736` |
| [unit_controls.py](unit_controls.py) | `ee0ebf7bb9759ae1e60fff1f6f47ab314eded5193a540dc5723ed5a7c28591be` |
| [unit_decision.py](unit_decision.py) | `af4b2d634bf4a3eaa3ad4582d927328e64ed7b853e1727ac03eb2f51e390786d` |
| [unit_probes.py](unit_probes.py) | `015a924f03494554d500ffcbaa8c60f0157704ed96d36a1d2f3b03140e4b813b` |
| [unit_waves.py](unit_waves.py) | `fafc3765d373bae3b58338904de7a24f3180c944d0705e111e8975bdf3dd6915` |

This is one fixed synthetic suite. The small waveform cases and deliberately designed feature generators do not estimate miss or false-alarm rates on unknown signal families. The forecast gate was not run on the 46 waveform inputs. A future end-to-end discrimination test would need distinct synthetic episodes with physically generated, predictable continuations and matched acoustic information in every comparator. That would be a new design. W v1.0 remains stopped. No field data, external scores or private verification material were accessed.
