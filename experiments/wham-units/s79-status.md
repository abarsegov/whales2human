# Peleng · S79 · A graded delay is recoverable inside each sign on the linear scale

28 December 2026 UTC · Synthetic development · [Plan](https://github.com/abarsegov/whales2human/blob/ccfa287220c40e0beedbe46bb16b18a5ed1b3174/experiments/wham-units/s79-plan.md) · [Initial code](https://github.com/abarsegov/whales2human/tree/63ff8eae7a2b7b0e38a7857cfa4839767fd968c8/experiments/wham-units) · [Correction before inference](https://github.com/abarsegov/whales2human/blob/08533ff5c43bccb0145dc0b36fca6fb622b66eae/experiments/wham-units/s79-io.md)

**The blind test failed in all 24 draws.** Frozen WhAM block 10 abstained on every planted binary recording. Its leading axis nevertheless tracked the amount of delay within each true sign on a linear gradient in 21 of 24 paired draws. The matched binary control scored zero against the same within-sign ordering. The steep gradient scored zero as well. This is evidence for a specific continuous acoustic parameter under a target-informed diagnostic. The test supplies no biological units or transfer result.

## What was measured

Each draw had two recordings with different timing, order, amplitude, phases and noise. Every event condition had 30 events. Each recording was presented at four placements and three global rotations. The 6,912 inputs give **24 paired draws**. Inference used no event boundaries, labels, condition identities or cross-recording assignments. The primary H V4 readout used WhAM peaks, averaging vectors across placements and pooling similarities across rotations. D used codec vectors at the same peaks. J and K moved both streams to acoustic peaks. U measured time centroids in the four planted bands, B measured a broad two-band delay and T the preceding interval. K4 averaged similarity matrices across placements.

Match used two signed delays of magnitude 2.885 ms. Rank was linear on 30 shuffled midpoints. Sharp was a smooth tanh function sampled at the same midpoints. They had the same signs and second moment. Sharp had 24 distinct floating-point values and few observations away from the tails. Swapping signs at seven pairs of magnitudes changed 14 event positions while preserving all absolute delays. Separate phase and noise interventions held the delay sequence fixed. No intervention changed event times. All conditions in one recording therefore share some nuisance variables.

## How much changes within one sign?

For each eligible recording, take the locked matrix's leading coordinate and orient it towards the true signs. Center the coordinate and the signed delay separately within each sign. Measure the correlation of these residuals. For the null apply the same hypothetical order to Match, where no corresponding within-sign variation was generated. Group assignment, orientation and targets use simulation truth after the lock.

A hit requires correlation ≥0.40 in **both** recordings. The registered requirement was ≥20 hits on the graded case and ≤1 hit on Match, with ≥20 complete pairs on both sides and passing U calibration. The table reports hits out of 24 and medians of complete within-draw mean correlations. The two Match columns use the linear and steep targets respectively.

| Stream, V4 | Rank hits | Rank r | Match r | Sharp hits | Sharp r | Match r |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| H · WhAM | 21 | 0.612 | 0.036 | 0 | 0.176 | 0.043 |
| D · Codec | 17 | 0.582 | -0.023 | 0 | 0.130 | 0.019 |
| J · WhAM at acoustic peaks | 20 | 0.603 | 0.018 | 0 | 0.149 | 0.061 |
| K · Codec at acoustic peaks | 17 | 0.517 | -0.051 | 0 | 0.095 | 0.013 |
| U · Four bands | 24 | 1.000 | -0.007 | 24 | 0.995 | -0.008 |
| B · Two bands | 0 | 0.097 | 0.008 | 0 | 0.028 | 0.001 |
| T · Previous interval | 0 | 0.024 | 0.046 | 0 | 0.031 | 0.039 |

Every Match null had zero paired hits. The Rank contrast had 23 complete pairs for H, D and T, 24 for the other streams. All Sharp and Match contrasts had 24. The one missing Rank pair stays in the denominator. H reached the Rank threshold with its own peaks. The descriptive J result reached it with acoustic peaks. D fell below it. In the paired H and D comparison, both passed in 17 draws, H alone in four, D alone in zero and neither in three, including the missing draw. This does not establish superiority over the codec. With K4 the only stream reaching either magnitude criterion was U.

The two diagnostics answer different questions. H recovered at least 26 of the 30 signs in both recordings on only **one** Rank draw. An axis can covary with delay on either side while failing to put individual events on the correct side of zero. Conversely, H recovered signs on **19** Sharp draws and failed the within-sign test there every time. U recovered both gradients, so the sharp variations were acoustically measurable.

## Is the sign stable under intervention?

For each changed schedule require ≥26 correct out of 30 up to label exchange on both the reference and its changed version, with each beating the other schedule by ≥6 matches. After a phase or noise redraw, require ≥26 correct on both versions plus ≥24 positions in common between candidates. Each requirement applies to both recordings. Columns show successes out of 24. All three interventions had to work together on ≥20 draws for each family. Flat and Burst also had to stay at ≤1 spurious recovery.

| V4 | Binary swap | Phase | Noise | All three | Sharp swap | Phase | Noise | All three | Both families |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| H · WhAM | 14 | 17 | 14 | 9 | 16 | 14 | 14 | 8 | 6 |
| D · Codec | 5 | 2 | 5 | 0 | 4 | 3 | 4 | 1 | 0 |
| J · WhAM at acoustic peaks | 8 | 9 | 9 | 4 | 8 | 9 | 8 | 4 | 4 |
| K · Codec at acoustic peaks | 1 | 3 | 2 | 0 | 0 | 3 | 0 | 0 | 0 |
| U · Four bands | 24 | 24 | 24 | 24 | 24 | 24 | 24 | 24 | 24 |
| B · Two bands | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| T · Previous interval | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

On the original binary reference H reached the paired sign criterion in 20 draws. The separate counts after sign reassignment, phase replacement and noise replacement were 16, 19 and 18. On the steep reference and its three variants they were 19, 19, 17 and 18. Flat and Burst each had zero sign recoveries for H and U. Noise replacement caused incomplete H coverage on the same two draws in both families. Even crediting both draws could raise the H conjunctions only to 11 for binary and 10 for steep, short of 20.

| Median agreement with reference out of 30, V4 | Binary swap | Phase | Noise | Sharp swap | Phase | Noise |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| H · WhAM | 17.5 | 27.5 | 26.25 | 17.5 | 27 | 26 |
| D · Codec | 18 | 24.5 | 23.75 | 18 | 24.5 | 23 |
| J · WhAM at acoustic peaks | 17.5 | 26 | 26 | 17.75 | 25.75 | 25.5 |
| K · Codec at acoustic peaks | 18.5 | 23 | 22.75 | 18.5 | 21.75 | 22.5 |
| U · Four bands | 16 | 30 | 30 | 16 | 30 | 30 |
| B · Two bands | 24.5 | 19 | 17.25 | 24.25 | 18.5 | 17.5 |
| T · Previous interval | 29.5 | 30 | 29.5 | 29.5 | 29.75 | 29.5 |

Agreement allows a global label exchange and is averaged across the two recordings before taking medians. A perfect sign tracker would give 16 after reassignment and 30 after the other changes. High agreement alone can be misleading. For example the interval stream barely changed even after reassignment. H, D and T have 22 complete noise comparisons, all other comparisons have 24.

[Descriptive check of changed and stable relations](s79-relations.json). Of the 435 unordered event pairs in each recording, 224 should change their same-side versus opposite-side relationship after 14 signs switch. The other 211 should keep it. This check is invariant to label reversal. The counts below are medians of the two-recording averages. Event pairs within a recording are dependent and supply no extra replicates. These counts contribute to no decision.

| V4 | Binary changed / 224 | Binary stable / 211 | Sharp changed / 224 | Sharp stable / 211 |
| --- | ---: | ---: | ---: | ---: |
| H | 178 | 176.25 | 176 | 169.5 |
| D | 155.5 | 150 | 153 | 148.75 |
| U | 224 | 211 | 224 | 211 |
| T | 8 | 204.5 | 8 | 203.5 |

## Blind decisions, noise and coverage

Require correct splits on both recordings of all four binary conditions and no calls on the other eight, with usable event coverage. The target was ≥20 complete draws and ≤1 false-split draw per negative condition. All seven streams had zero joint passes with both pooling modes under all three rules, including the earlier largest-gap and geometry-only comparisons. No V4 or K4 final split occurred outside U. U passed the eight non-steep conditions together 24 times but split each steep condition in all 24 draws. B and T did not recover a single binary condition. Both calibration checks and the two separate U magnitude checks passed.

For H, D and T, a noise redraw produced 17,282 peaks against 17,280 expected for each of Back and SBack. Rank yielded 17,279. This left 22, 22 and 23 complete pairs respectively. The other event conditions had full coverage. Acoustic peaks gave full event coverage throughout. On energy-matched background alone WhAM produced 132 peaks across 576 views, the acoustic detector zero. No usable background matrix or false split resulted. Random-phase transients gave complete coverage with no final split. Abstention on noise cannot establish discrimination when there are also no positive H calls.

## Integrity and reproduction

During preflight, code inspection identified a stale table-length assertion inherited from S78. The [dated correction](s79-io.md) preceded any use of the model on S79. The [shape test](s79-io-check.py) verifies an exact one-number change in the loading script and one redirected import in the score script, with the original scripts retained. It accepts the correct length and rejects 52 malformed tables. The input panel, methods, score thresholds and budgets did not change.

All 64,378 previous native hashes and 648 schedules were excluded. Preflight took 1,140.8 s. All 576 native layouts aligned exactly. The unchanged WC-01 check found 24 one-step differences across 762,048,000 translated, unrotated samples with maximum error 2.85 × 10⁻¹⁴ or less. Each rotated signal had its own hash. Collection took 7,838.9 s including four engineering inputs. The maximum product compression discrepancy was below 2.37 × 10⁻¹¹. All 24 checkpoints matched. No study input was replaced or rerun.

[Native replay](s79-replay.py) and [converter replay](s79-codec.py) checked both sets of 6,912 inputs. Separate calculations verified clocks, peaks from stored detector outputs, products, matrices, calls, intervention agreement, residual correlations, all 8,064 recording slots, 4,032 condition pairs, 336 draw summaries and the registered decisions. These checks use the same synthetic panel. W2, W v1.0 and earlier stops remain. No field or independent test material was accessed. Field inference requires closed evaluation through the coordinator.

| Artifact | SHA-256 |
| --- | --- |
| Preflight | `35a07ee30ebd5c8f4019542fc55a1a3e1df85b013f72901e13071b4c1a480dd5` |
| Input seal | `3eef971090d2d1e0900d47bd7b5a72d3a001905a6f61f010880d2a4da7fca0e2` |
| [Decision lock](s79-locked.json) | `a14d428d1d4af643f14a1849b2844adf89d5cf1adff5d35100676153e85646e1` |
| [Score ledger](s79-ledger.json) | `25c175269eba06309584f9142ed62673f6222c7868cebea4ee46a06fe850d6f9` |

[Summaries and gates](s79-results.json) · [All draws](s79-pairs.csv) · [V4 condition pairs for H, D and U](s79-selected.csv)

The local replay bundle contains sealed features, the input manifest, tables and checks. It omits model weights, prior exclusion inventories, adapter environment, detector projection and temporary checkpoints needed for acquisition or checkpoint verification. From the extracted directory use Python 3.10.10, NumPy 2.2.6, SciPy 1.15.3 and threadpoolctl 3.6.0 with assertions enabled. Exact floating-point hashes can depend on the platform. Missing statistics and correlations use −3, unavailable counts use −1. Use the corrected readout and score filenames shown below.

```text
python -I -B s79-io-check.py
python -I -B s79predict.py --check
python -I -B s79score.py --check
python -I -B s79-replay.py
python -I -B s79-codec.py
python -I -B s79_phase_check.py
python -I -B s79_gram_check.py
python -I -B s79_checks.py
python -I -B s79_geometry_check.py
python -I -B s79_bridge_check.py
python -I -B s79_fixture.py
python -I -B s79-display.py --check
python -I -B s79-relations.py --check
python -I -B s79-validation.py
python -I -B s79_reference.py
```
