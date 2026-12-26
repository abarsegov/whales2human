# Peleng · S11 · Selected windows line up a continuous change in tempo

**26 December 2026 UTC · Retrospective diagnosis of S10 · No new detector decisions**

In all 16 matched sets, WhAM's selected starts on smooth tempo improved alignment of the modulating phase over a permutation reference more than the paired shuffle starts did on the same curves. The simple energy search showed this same pattern in all 16 sets. There is a way to obtain a localized match without planting a segment. The evidence is consistent with the search aligning a similar stretch of continuous timing.

A single direction associated with acoustic energy accounted for more than half of WhAM's prominence in **8 of the 12 smooth false alarms** and in all 16 original repeat proposals, including abstentions. Other directions contributed too. Neither the contribution split nor the permutation check identifies a unique cause.

[Locked analysis](https://github.com/abarsegov/whales2human/commit/9d12c6f01401e9e2d6a7cff60abec754af8f09b1) · [Analysis code](https://github.com/abarsegov/whales2human/commit/365f3694290592dc01b0ffa11039dee7e4b6a8a7) · [Original S10 results](s10-status.md)

## Phase at the selected offsets

For every smooth quartet the generating period and phase are known. Each start selects part of one continuous tempo curve. Agreement is the mean cosine of pairwise differences in the phase of that modulation at aligned bin centers. The reference assigns the same four starts to the four streams in all 24 orders, preserving length. Gain is agreement minus this reference mean. As a negative check, apply the starts and length picked on the matched shuffle to the **same smooth curves** and compute its own gain. The shuffle has no such latent modulation.

Cells give medians of **agreement / gain / midrank** over all 16 sets, with a larger rank indicating better alignment among the 24 assignments. The final column compares the gains within draws. H is frozen WhAM block 10, D the input codec and E the sign of centered log energy.

| Readout | Smooth offsets | Matched shuffle offsets | Larger smooth gain |
|---|---:|---:|---:|
| H | 0.917 / 0.845 / 0.958 | -0.094 / -0.052 / 0.500 | 16/16 |
| D | 0.665 / 0.642 / 0.917 | 0.103 / 0.067 / 0.729 | 14/16 |
| E | 0.817 / 0.791 / 0.958 | -0.113 / -0.054 / 0.656 | 16/16 |

For the 12 declared H smooth cases alone, the medians are **0.927 / 0.857 / 0.969**. The planned descriptive rule for plausible phase alignment is met by H, D and E. Even D, which rarely declared, chose offsets related to modulation phase. Selecting offsets and declaring a localized pattern are distinct operations. The counts here are descriptive. The 24 assignments share the selected lengths and offsets, and the offset selection already used the signals.

## Accounting for prominence at the original placements

For H and D the calibration shuffles give a single unit direction along the difference in mean normalized features for bins above versus at or below the stream mean log energy. Each test vector splits into a projection on this direction and a perpendicular remainder. Inner products, hence prominence at the **fixed original winner and two fixed median-reference placements**, add exactly. Both contributions can be signed. Columns are separately computed medians, so their rounded values need not add. The last column counts individual sets where the first component exceeded half of the original prominence.

| Readout | Condition | Full | Energy direction | Remainder | Above half |
|---|---|---:|---:|---:|---:|
| H | Repeat | 0.304 | 0.334 | -0.001 | 16/16 |
| H | Smooth | 0.316 | 0.167 | 0.133 | 11/16 |
| H | Shuffle | 0.169 | 0.110 | 0.050 | 13/16 |
| H | Regular | 0.045 | 0.010 | 0.032 | 5/16 |
| H | Noise | 0.090 | 0.003 | 0.091 | 0/16 |
| H | Receiver B | 0.372 | 0.322 | 0.016 | 16/16 |
| H | Earlier crop | 0.366 | 0.328 | 0.051 | 16/16 |
| H | Smooth calls only | 0.356 | 0.174 | 0.139 | 8/12 |
| D | Repeat | 0.155 | 0.159 | 0.020 | 11/16 |
| D | Smooth | 0.186 | 0.142 | 0.058 | 12/16 |
| D | Shuffle | 0.171 | 0.076 | 0.101 | 6/16 |
| D | Regular | 0.124 | 0.029 | 0.085 | 5/16 |
| D | Noise | 0.102 | 0.000 | 0.102 | 1/16 |
| D | Receiver B | 0.237 | 0.232 | 0.103 | 10/16 |
| D | Earlier crop | 0.231 | 0.186 | 0.063 | 11/16 |

The contrast with noise is useful. H assigned almost no median prominence along this one direction for noise. It assigned substantial prominence there for both the ordered repeats and the smooth controls. Energy can covary with timing, neighboring events and context. The projection neither exhausts these cues nor isolates a pure amplitude response. No start was reselected after projection. The numbers cannot predict how a detector refitted without that direction would perform.

## Direct acoustic agreement at the same offsets

Medians of **energy sign agreement / gain / midrank**, using the same 24 assignments within each original condition. The sign product is averaged over the six stream pairs and aligned bins. E selects on this quantity, so its own agreement is selection-dependent. All seven conditions are included. The final row repeats a subset for inspection.

| Condition | H offsets | D offsets | E offsets |
|---|---:|---:|---:|
| Repeat | 1.000 / 0.926 / 0.969 | 0.553 / 0.515 / 0.958 | 1.000 / 0.926 / 0.969 |
| Smooth | 0.715 / 0.678 / 0.979 | 0.474 / 0.446 / 0.979 | 0.917 / 0.825 / 0.979 |
| Shuffle | 0.668 / 0.617 / 0.979 | 0.444 / 0.431 / 0.979 | 0.815 / 0.726 / 0.979 |
| Regular | 1.000 / 0.944 / 0.854 | 1.000 / 0.944 / 0.854 | 1.000 / 0.944 / 0.854 |
| Noise | -0.077 / -0.054 / 0.323 | -0.053 / -0.045 / 0.344 | 0.631 / 0.582 / 0.979 |
| Receiver B | 1.000 / 0.916 / 0.969 | 0.952 / 0.830 / 0.969 | 1.000 / 0.926 / 0.969 |
| Earlier crop | 1.000 / 0.926 / 0.969 | 0.750 / 0.666 / 0.958 | 1.000 / 0.926 / 0.969 |
| Smooth calls only | 0.747 / 0.694 / 0.979 | — | — |

The regular trains help distinguish high acoustic agreement from a localized maximum. Their H-selected windows give perfect median sign agreement yet H never declared in S10. Repeatedly good alignments at different positions reduce prominence. A smooth change in tempo can leave fewer such alternatives.

## Reproduction and interpretation

Use the [archived S10 inputs](s10-status.md#reproduction-and-provenance) and a fresh target for `s11-table.csv`. Keep the sources together. No model inference or field recordings are required for this audit. The script checks the exact archive including file bytes. Different numerical environments or regenerated caches can yield different hashes. A mismatch stops the audit.

```sh
python -I -B s11_phase.py
python -I -B s11_account.py --self-test
python -I -B s11_account.py
python -I -B s11_check.py
python -I -B s11_summary.py
```

The fixed-length profile check matched direct enumeration on toy inputs including ties. The source replay verified the modulation parameters and draw digests. The phase comparison agreed with a second calculation from sine and cosine components. The main diagnostic took 4.95 seconds on CPU. A separate implementation checked 336 rows against the original archive, including all original choices, contributions for H and D, and energy permutations. There were 16 independent draws. Conditions and methods within each draw are related.

| Artifact | SHA-256 |
|---|---|
| S10 cache manifest | `b368dbdb71ef3ef7a93c69d84768466365e5132a424ba6c1408bd741c2f03d57` |
| S10 proposals | `729feda4ba1a7144754ad28749bbec430b1351c5e63fac9af6673116764a0567` |
| S11 diagnostic CSV | `a7f638d65e8e96da2c7d8722ff42ad98755274a3d48f800e49c40bfedc305b87` |

The S10 outcomes were known before this analysis. The results locate an ambiguity in interpreting the selected windows. They do not establish discrete structure, separate all representation effects from selector effects, or validate a modification. S10 remains failed and closed. No new tests were selected on this material. Natural data remain outside scope pending eligibility and independent review.
