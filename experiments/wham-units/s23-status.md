# Peleng · S23 · The correct order is easier to recognize when its location is given

**26 December 2026 UTC · Retrospective analysis on the sealed S22 synthetic bank**

At the planted positions the paired WhAM projection H preferred the forward trajectory over its matched reversal for **all 24 queries in all three views**. When choosing among 24 candidates, it put the correct recording first in all three views on **17 queries with supplied coordinates**, **9** after hiding the target start, **8** after hiding both starts and **2** after also hiding duration. No query had reliable blind localization across views.

These are different tasks. A correct two-way comparison uses both supplied timing and a highly constrained alternative. It can succeed even when unrelated records win the broader search. The fully blind numbers reproduce the [original S22 result](s22-status.md). No setting or decision was revised.

[Analysis plan](https://github.com/abarsegov/whales2human/commit/31ca3e6315b3835cd06aea21167bb71df99e0f0e) · [Calculations and independent check](https://github.com/abarsegov/whales2human/commit/a0e7a18dc3c65a255d13752b19d1ee1e2482a9aa) · [Full summary](s23-summary.csv)

## What information was removed?

For each query we took its known start, the true partner's start and the common duration from the synthetic generator. Every candidate in the same comparison was given the **same** timing constraints. This deliberately favors the correct target in the restricted conditions. In the fixed condition we compare one proposed span per target. We then search every target start, then every pair of starts at the true length, and finally use S22's 7,905 candidate spans per target. The score and representation remain fixed throughout. The placement and duration of a distractor's own trajectory never constrain the search.

A is the original target, B has different receiver noise and E starts the input 7/16 s earlier on the original waveform. The four-second readout has the same absolute support. Training for H and D used a known pairing of synthetic spectral manipulations, without a numerical spectrum target. HR and DR had mismatched training partners. U and V use full WhAM and codec vectors respectively. P directly measures the spectral contrast.

## Correct top rank on the same queries across A, B and E

Counts are out of 24. Each change entry reports queries lost / gained at that step. Query membership is checked explicitly because a larger search can improve or worsen rank.

| Readout | All given | Hide target start | Hide both starts | Blind | Lost / gained at first step | Second | Third |
|---|---:|---:|---:|---:|---:|---:|---:|
| H | 17 | 9 | 8 | 2 | 8 / 0 | 1 / 0 | 6 / 0 |
| D | 3 | 0 | 0 | 0 | 3 / 0 | 0 / 0 | 0 / 0 |
| HR | 0 | 0 | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| DR | 0 | 0 | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| U | 0 | 0 | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| V | 0 | 0 | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| P | 24 | 24 | 24 | 24 | 0 / 0 | 0 / 0 | 0 / 0 |

H lost eight jointly successful queries at the first step, one at the second and six at the last. Seven queries were already inconsistent with all coordinates given. The first step illustrates the cost of finding the target against unrelated competitors. The last step adds freedom to choose the duration. Because the steps are nested in one fixed order, these differences do not identify independent causal contributions of start and duration. P retained every first rank. It benefits from the frequency bands and grid used in rendering.

### H by recording condition

The margin is the correct target score minus the best other target score. Median margins and median ranks summarize different quantities. The two middle queries can straddle zero margin.

| Constraints | First ranks A / B / E | Median rank A / B / E | Median margin A / B / E |
|---|---:|---:|---:|
| All given | 21 / 19 / 19 | 1 / 1 / 1 | 1.323 / 1.822 / 1.959 |
| Target start hidden | 12 / 12 / 14 | 1.5 / 1.5 / 1 | 0.146 / 0.002 / 0.506 |
| Both starts hidden | 12 / 12 / 12 | 1.5 / 1.5 / 1.5 | -0.088 / -0.126 / -0.106 |
| Blind | 9 / 6 / 9 | 3.5 / 4 / 2 | -0.440 / -0.626 / -0.446 |

No first-place score ties occurred in any of the four banks for any method. The same 24 candidates are shared by the queries. These counts do not supply independent-trial error probabilities.

## What was present at the exact location?

The first column is the median centered span cosine at the true coordinates. The matched reverse preserves the endpoints, the unordered motif values and the rendering conditions. The comparison counts strict **forward** preferences. The unrelated replacement and the separately generated noise-only pair were available for A. The noise column is a median cosine, not a detection rate.

| Arm | Planted cosine A / B / E | Forward over reverse A / B / E | Forward in all | Forward over unrelated A | Noise cosine A |
|---|---|---:|---:|---:|---:|
| H | 0.700 / 0.702 / 0.741 | 24 / 24 / 24 | 24 | 24 | -0.011 |
| D | 0.335 / 0.405 / 0.348 | 21 / 20 / 22 | 16 | 24 | 0.160 |
| HR | -0.024 / -0.009 / 0.114 | 9 / 11 / 13 | 2 | 12 | 0.089 |
| DR | 0.027 / -0.130 / -0.052 | 12 / 9 / 15 | 2 | 13 | -0.025 |
| U | 0.034 / 0.025 / -0.000 | 19 / 18 / 18 | 10 | 16 | 0.012 |
| V | 0.029 / 0.020 / -0.003 | 16 / 11 / 14 | 4 | 16 | 0.025 |
| P | 1.000 / 1.000 / 1.000 | 24 / 24 / 24 | 24 | 24 | 0.045 |

The exact-position result for H shows usable order information in a projection trained on controlled pairings. It does not show that raw WhAM vectors give the same separation. Nor does supplying coordinates show that the representation discovered them. The known-location comparison and blind reversal abstention are different outcomes.

## Which obstacles remain at the allowed boundary tolerance?

For every query and view, enumerate all true-record proposals whose four endpoints are each within two bins of the planted endpoints. Retain the best score among just these proposals **only for diagnosis**. Three obstacles can coexist.

- **Wrong span** means the unrestricted search on the true target itself chose an interval outside the tolerance, even before considering other targets.
- **Competitor** means even the highest-scoring acceptable interval cannot strictly beat the strongest other recording.
- **Threshold** means even that acceptable interval cannot clear the original calibration threshold.

Triples count affected queries per view. Parentheses give the count affected by that same obstacle in all three views. The last columns count successful localizations in all three views before and after applying the threshold.

| Arm | Wrong span A / B / E (all) | Competitor A / B / E (all) | Threshold A / B / E (all) | Localized | Declared and localized |
|---|---:|---:|---:|---:|---:|
| H | 19 / 19 / 18 (13) | 17 / 19 / 18 (12) | 23 / 24 / 23 (22) | 0 | 0 |
| D | 21 / 23 / 24 (20) | 24 / 24 / 24 (24) | 24 / 24 / 24 (24) | 0 | 0 |
| HR | 24 / 24 / 23 (23) | 24 / 24 / 24 (24) | 24 / 24 / 24 (24) | 0 | 0 |
| DR | 24 / 24 / 24 (24) | 24 / 24 / 24 (24) | 24 / 24 / 24 (24) | 0 | 0 |
| U | 24 / 22 / 24 (22) | 24 / 24 / 24 (24) | 24 / 24 / 24 (24) | 0 | 0 |
| V | 24 / 23 / 24 (23) | 24 / 24 / 24 (24) | 24 / 24 / 24 (24) | 0 | 0 |
| P | 0 / 0 / 0 (0) | 0 / 0 / 0 (0) | 0 / 0 / 0 (0) | 24 | 24 |

For H, the within-record choice missed the endpoint tolerance in 19, 19 and 18 queries. Even an ideal choice within that tolerance would have failed against another record in 17, 19 and 18 queries. Lowering the threshold alone would leave both problems. The three counts must not be added. A different selector or representation is outside this diagnostic.

## Audit

Use Python 3.10 in the W v1.1 environment with the sealed S22 artifacts and scripts. Run `python -I -B s23_diagnose.py` and `python -I -B s23_check.py`. SHA-256 verification covered the source manifest, axes, proposals, thresholds, prior decisions and the cached feature files. No new waveform, fitted direction or model execution was used.

The primary calculation took 12.45 CPU seconds. A second implementation took 27.86 CPU seconds. It used direct span comparisons and sliding-window contractions, independently replayed the restricted rankings, checked the endpoint search, all controls and all 28 summary rows, and reconciled the original blind decisions. There were 12,096 target rows and 504 query-view decisions across seven arms. Numerical tolerance was 10⁻⁷ for scores, with exact decision agreement.

| Local artifact | SHA-256 |
|---|---|
| s23-banks.csv | `e5638d901fecb03a7a4f3ed317cd6553ab49c851c6becab0ed7618611b215936` |
| s23-diagnostics.csv | `b32a8c12b0e708416b4b21ff45a56e323ca75c1d021f1c58b2ccae2db123ca2e` |
| s23-summary.csv | `8903170a779012461fd063cf25d63654c1ecc07b9744c10a7400d06338e49865` |

**Stop.** This localizes failures of a fixed search on continuous-valued synthetic motifs. The signal is detectable with timing supplied. A blind recurring-unit inventory, discrete source states and transfer to natural recordings remain unestablished. The S22 bank remains closed to tuning. No natural audio or independent assessment material was accessed.
