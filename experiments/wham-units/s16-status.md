# Peleng · S16 · What persists on the same recordings?

**26 December 2026 UTC · Retrospective synthetic evidence audit · No field decision**

**There is transferable spectral information in the tested frozen WhAM representation. Reliable blind discovery of recurring units has not been demonstrated.** The strongest positive findings use an acoustically trained projection. With that projection, spectral tracking in S13 persisted on 22/24 binary draws across three recording views, and change ranking in S14 persisted on 23/24 sharp draws. Accurate state recovery and thresholded transition detection each persisted on 0/24. In S15 only 1/24 draws combined accurate localization of both spans with rejection of the matched reverse across all views.

These are different questions on different synthetic draws. They cannot be read as a sequence of filtering steps on the same examples. The results apply to one clock, one primary layer and specified readouts. The projection learned from S4 amplitude spectra. None of this is a positive unsupervised result on sperm whale recordings.

[Retrospective analysis plan](https://github.com/abarsegov/whales2human/commit/9e407ba9ab399c8f6badd4ac2d5732af7633bf8c) · [Reconciliation and independent checker](https://github.com/abarsegov/whales2human/commit/4e48a81d914ce21d9fc572e1c989c4cdc1b0ef24) · [Draw-level data](s16-draws.csv)

## Decisions by hypothesis

| Hypothesis | Evidence and limits | Assessment |
|---|---|---|
| Spectrum is accessible under acoustic supervision | S13 H met its tracking rule on the **same 19/24 draws across all eight signal conditions**. D did so on 0/24. Correct training alignment helped. The generators share carriers and a measurement scheme. | Supported for this transfer |
| Raw frozen vectors reveal repeatable structural boundaries by themselves | S14 raw U met the sharp ranking threshold on the same 1/24 across views. S15 U localized both spans with reversed-target abstention on 0/24 across views. | Unsupported for these readouts |
| A learned spectral contrast can point to changes | S14 H ranked sharp locations on 23/24 across views. It also emphasized smooth transition centers. The calibrated detector missed the positive F1 gate on every draw. | Supported for ranking only |
| The same order can be recovered without given boundaries | S15 H favored the original order on 15/24 across views. The original rule required at least 20/24 in each view and failed on the shifted crop. P located all positives but also fired on reversals. | No complete pass |
| A reliable change or two preferred levels establish a discrete inventory | S6, S10, S12 and S13 give continuous counterexamples. [S14's exact twins](s14-limit.md) show that some latent paths between emissions are observationally identical. | Inference rejected in general |
| These results transfer to natural recordings | No verified independent field panel entered any study. [S8](s8-feasibility.md) documents the missing provenance and input conditions. | Unknown |

## Matched comparisons

Every row has 24 draws. Each triple gives counts for the original, second receiver and earlier crop. “All” counts the intersection of the three sets. “Any” counts the union. A row with many successes in at least one view can still be unreliable on a single draw. The definition differs by study.

| Study | Signal criterion | Stronger criterion |
|---|---|---|
| [S13](s13-status.md) | On binary input, correlation ≥.50 with P and gain ≥.20 over the corresponding shifted-training control | Actual declaration plus signed accuracy ≥.90 and transition F1 ≥.80 |
| [S14](s14-status.md) | AUC ≥.80 ranking nominal sharp edges above more distant candidates | Sharp F1 ≥.80 together with abstention on the matched 800 ms ramp |
| [S15](s15-status.md) | Best forward score strictly exceeds the matched reverse score | Both hidden spans localized within two bins with a declaration and no matched reverse call |

H and D are WhAM and codec spectral decoders. HL and DL use shifted training targets. U and V are the corresponding raw feature vectors. P measures the contrast directly. The S13 tracking criterion is only defined for H and D. The stronger outcomes are components of earlier gates, not new acceptance criteria. Order ranking and joint localization need not be nested on individual draws.

| Test | Arm | Signal by view | All | Any | Stronger by view | All | Any |
|---|---|---:|---:|---:|---:|---:|---:|
| S13 | H | 24 / 22 / 24 | 22 | 24 | 0 / 0 / 0 | 0 | 0 |
| S13 | D | 3 / 3 / 3 | 0 | 7 | 0 / 0 / 0 | 0 | 0 |
| S14 | H | 24 / 23 / 24 | 23 | 24 | 0 / 0 / 0 | 0 | 0 |
| S14 | D | 10 / 12 / 15 | 4 | 21 | 0 / 0 / 0 | 0 | 0 |
| S14 | U | 5 / 5 / 4 | 1 | 10 | 0 / 0 / 0 | 0 | 0 |
| S14 | V | 3 / 3 / 1 | 0 | 7 | 0 / 0 / 0 | 0 | 0 |
| S14 | HL | 7 / 8 / 11 | 2 | 15 | 0 / 0 / 0 | 0 | 0 |
| S14 | DL | 9 / 6 / 9 | 3 | 13 | 0 / 0 / 0 | 0 | 0 |
| S14 | P | 24 / 24 / 24 | 24 | 24 | 24 / 24 / 24 | 24 | 24 |
| S15 | H | 20 / 20 / 19 | 15 | 24 | 5 / 3 / 3 | 1 | 7 |
| S15 | D | 12 / 14 / 14 | 4 | 23 | 0 / 0 / 1 | 0 | 1 |
| S15 | U | 14 / 13 / 9 | 4 | 21 | 0 / 0 / 0 | 0 | 0 |
| S15 | V | 10 / 11 / 10 | 1 | 20 | 0 / 0 / 0 | 0 | 0 |
| S15 | HL | 9 / 11 / 14 | 2 | 21 | 0 / 0 / 1 | 0 | 1 |
| S15 | DL | 8 / 9 / 12 | 1 | 20 | 0 / 0 / 0 | 0 | 0 |
| S15 | P | 24 / 24 / 24 | 24 | 24 | 17 / 17 / 17 | 17 | 17 |

### Who succeeded on the same draws?

Each cell gives four mutually exclusive counts in this order — **both / H alone / comparator alone / neither**. A success requires the criterion in all three views. In S15, H's order advantage over U includes 13 draws won by H alone and two by U alone. This comparison concerns complete pipelines, including supervision and differing feature dimensions.

| Test | Comparator to H | Signal | Stronger |
|---|---|---:|---:|
| S13 | D | 0 / 22 / 0 / 2 | 0 / 0 / 0 / 24 |
| S14 | D | 4 / 19 / 0 / 1 | 0 / 0 / 0 / 24 |
| S14 | HL | 2 / 21 / 0 / 1 | 0 / 0 / 0 / 24 |
| S14 | U | 1 / 22 / 0 / 1 | 0 / 0 / 0 / 24 |
| S15 | D | 4 / 11 / 0 / 9 | 0 / 1 / 0 / 23 |
| S15 | HL | 1 / 14 / 1 / 8 | 0 / 1 / 0 / 23 |
| S15 | U | 2 / 13 / 2 / 7 | 0 / 1 / 0 / 23 |

## Where the evidence comes from

- [Clock checks](clock-status.md) established technical alignment for the W v1.1 adapter. The [initial waveform discrimination test](unit-status.md) found stable boundaries during a continuous sweep. Technical repeatability alone was insufficient.
- **Same 16 S4 matched draws.** [S4](s4-status.md) found zero positive votes for the state-augmented Q forecast on switched inputs. [S5](s5-status.md) called all 16 switched inputs smooth and all 16 randomized inputs switched with H's temporal projection. [S9](s9-status.md) recognized receiver copies in every H shape choice but failed distant shape recurrence. These analyses reuse records.
- **Same 16 S6 test draws.** [S6](s6-status.md) obtained zero correct grid sizes in 32 five- or eight-state conditions for each H readout. Direct power recovered 32/32 but also labeled jittered continuous directions as eight states. [S7](s7-status.md) formed eight disjoint pairs from the same draws. Mean shape ranks were 51.65% for H and 94.68% for the acoustic control.
- **Same 16 S10 test draws.** [S10](s10-status.md) called 11 ordered repeats and 12 continuously changing tempi with H. [S11](s11-status.md) reused those decisions. Its energy-related direction accounted for over half the prominence on eight of those 12 smooth calls. No causal ablation was performed.
- **Fresh draws in each of S12–S15.** [S12](s12-status.md) missed all 24 binary positives with the first WhAM component. Direct power recovered all 24 and called 20 saturated continuous controls. S13 repeated the source design with a new seed and the earlier decoder. S14 and S15 changed the tasks and used new draws with the same frozen decoder. Independent random draws do not remove dependence on the chosen generator family, prior analysis or common map.
- [S8](s8-feasibility.md) is an inventory of metadata, not an experiment or evidence about the model.

## Audit trail and stop

The S13–S15 intersections were computed after the marginal results were known. This is a consistency check without inferential significance claims. No new model inputs, selected layers, thresholds or score changes. A duplicate copy or a correlated perturbation is never a new draw. For the audit, place the original S4–S15 CSV tables (excluding S8) and S13–S15 ledgers beside the scripts. The input SHA-256 values are in [s16_audit.py](s16_audit.py). S4 and S5 were compared to the archived branch copies. The other hashes matched the recorded study artifacts.

```sh
python -I -B s16_audit.py
python -I -B s16_check.py
```

Use a fresh output directory with the inputs and scripts, omitting the published S16 outputs before reproduction. The script refuses overwrites. Each of the 384 draw-by-arm rows stores two three-character masks, in original/B/earlier order (1 means success), plus the S13 eight-condition indicator. Read masks as text. The independent checker matched all masks, paired counts and previous marginal ledgers. CSV SHA-256 `863a5fc25e957c53d17532c8c02203c098aa599af950f1b53661e8f5f6d26394`.

Do not advance these readouts to a field claim. The [original protocol](plan.md) remains stopped. An eligible independent panel would require provenance, separation of linked encounters, animals and copies, synchronized receivers, noise controls, defensible training separation and coordinator-run evaluation. No independent test information was requested or accessed.
