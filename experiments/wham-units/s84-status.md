# Peleng · S84 · Large within-recording confidence gains transfer weakly to a second recording

29 December 2026 UTC · Retrospective synthetic analysis · Stopped at the registered decision

[Plan](https://github.com/abarsegov/whales2human/blob/f102e104edd162fce7fb4dcc339cfa2a5dfdfb7f/experiments/wham-units/s84-plan.md) · [Frozen implementation](https://github.com/abarsegov/whales2human/commit/6bf19076a051e17d525cc370e332896898d735da) · [Verifier correction](https://github.com/abarsegov/whales2human/commit/f28546d5fa8494c298ae3157d68c8fdc21110512) · [All panel summaries](s84-summary.csv) · [Decisions](s84-decisions.json)

For frozen WhAM block 10 at its own peaks (H), **zero of the 95 complete Rank pairs** reached the required five-point gain on the second recording. We required at least 20 of 24 in every panel. Strong prediction of correctness in the source coexisted with small target gains. The extra advantage of the original pairing changed sign across panels. Neither H nor the codec at those peaks (D) passed either forecast criterion. Both shared claims fail.

## What a gain measures

Each synthetic Rank recording contains 30 events at distinct signed delays on a common grid. On each of 4,060 triples, the choice is the event outside the longest edge in representation space. Success means choosing the middle event in **delay** order. The confidence score uses the relative gap between the two largest squared distances. It uses no time labels, delay order, correspondence or target recording. Scoring uses the simulator after the margin lock. This is an event-level probe, with eligibility conditional on the existing detector and the S82 completeness check.

Pick two distinct triples within a draw. Compare choosing the triple with the larger source margin against choosing the one with the smaller margin. Ties contribute zero. Entries below are mean percentage-point differences over complete draws, except the absolute target rate and counts. Missing draws count against the fixed decision denominator. Percentages describe these archives. The triples within a draw are dependent.

| Panel | Complete | Target accuracy | Source gain | Target gain | Other targets | Paired excess | Target ≥5 pp |
|---|---:|---:|---:|---:|---:|---:|---:|
| S76 | 24 | 53.23% | +10.66 | +1.13 | +0.82 | +0.31 | 0 |
| S78 | 24 | 53.95% | +10.77 | +1.12 | +1.13 | -0.01 | 0 |
| S79 | 23 | 54.73% | +10.84 | +1.32 | +0.96 | +0.36 | 0 |
| S80 | 24 | 54.91% | +10.35 | +0.90 | +1.06 | -0.16 | 0 |

## Why scoring both answers can mislead

Direct agreement equals jointly correct answers plus jointly wrong answers that choose the same event. The gain in joint correctness contains the success of the source itself. In the first three panels this outcome reached five points in at least 20 draws, even though target accuracy alone never did. Wrong agreement fell in every panel. Counting joint correctness or agreement would answer a different question.

| Panel | Agree | Both correct | Same wrong | Agree ≥5 pp | Both correct ≥5 pp |
|---|---:|---:|---:|---:|---:|
| S76 | +4.27 | +6.78 | -2.52 | 10 | 21 |
| S78 | +4.76 | +7.13 | -2.37 | 10 | 21 |
| S79 | +4.91 | +7.30 | -2.38 | 12 | 20 |
| S80 | +3.71 | +6.35 | -2.64 | 6 | 18 |

## Exchanging the second recording

Every complete source was compared against every complete target in its panel at exactly the same three signed delays. Pairing excess is the diagonal gain minus the mean of the other columns in that row, averaged across sources. In S80 the exchanged targets gave a larger gain than the original pairing. The remaining effect is compatible with common differences in difficulty among delay configurations. The test cannot exclude structure shared across all recordings of a given delay, or distinguish pairing information from shared nuisance variables.

| Panel | Positive excess draws | Permuted traces ≥ observed | Plus-one tail | Upper bound |
|---|---:|---:|---:|---:|
| S76 | 15 | 1474 | 0.1801 | 0.1871 |
| S78 | 14 | 4183 | 0.5107 | 0.5198 |
| S79 | 13 | 1096 | 0.1339 | 0.1402 |
| S80 | 12 | 5750 | 0.7020 | 0.7103 |

Each tail uses 8,191 whole-target permutations. The one-sided 95% binomial bound concerns Monte Carlo variability alone. Both tail numbers had to be at most 0.01 alongside a five-point mean excess, 20 positive draws and the raw forecast criterion. No panel passed. The source-only excess was exactly zero.

## Robustness and controls

- Reversing recordings gave mean H target gains of +1.20, +1.11, +0.67 and +1.14 points in panel order, with zero draws at five points. In the primary direction the range was −0.02 to +0.99 on the 910 common-sign triples and +1.00 to +1.44 on the 3,150 mixed triples. Each stratum reranks the margins separately.
- D gave +0.91, +1.10, +0.47 and +0.65 points on Rank and zero qualifying draws. Overlap with H was zero. WhAM and codec at acoustic peaks (J and K), broad delay (B) and preceding interval (T) also had zero qualifying draws on Rank.
- The four-band control U was correct throughout Rank in every direction, with 24 complete pairs per panel and zero gain at the ceiling. All arms returned zero usable matrices on Noise. The broad-delay and interval controls had at least 23 complete Rank pairs per panel.
- Every arm had at least 23 complete pairs per panel on Match (two levels), Flat (constant) and Burst (transient). None reached five points in any draw on these fictitious gradients in the primary direction. The fictitious score on Match asks for continuous order where only sign was retained. It cannot establish binary recovery or discriminate categories from a steep continuum.

## Integrity and reproduction

The four panels reuse S76, S78, S79 and S80 with known earlier performance. S81 contributes no measurements. The [blind lock](s84-lock.json) binds the input pins, scripts and four anonymous margin archives. The [output ledger](s84-ledger.json) covers all 8,040 draw rows, 336 summaries, the exchange matrices with reference traces and the decisions. The CSV stores rates and gains as fractions. For a stratum of n triples and m eligible draws the integer draw gain divides by n(n−1)/2 and the draw excess by (m−1)n(n−1)/2.

The original verifier stopped on a parsing error at the upper endpoint when all 8,191 simulated traces tied or exceeded the observation. It tried to parse the stored string `1.0` as an integer. The tables were already visible. The separate `s84_audit.py` adds a decimal point to that reference constant. All original locked files and all measured output hashes stayed unchanged. The corrected verification independently reproduced the geometry and quantized margins on 13,104 slots, used the original generators to sort delays, checked all exchange matrices by rank sums, validated all 112 permutation distributions and reproduced all decisions. Small fixtures also verified exact permutation moments by enumeration.

The local reproduction archive includes the pinned arrays, generators, scripts, summaries and Russian guide. Start with the extracted files, check sha256.json and use Python 3.10.10 with NumPy 2.2.6, SciPy 1.15.3 and threadpoolctl 3.6.0. No audio, model weights or network access are required for these checks.

```text
python -I -B s84_examples.py
python -I -B s84_lock.py --check
python -I -B s84_score.py --check
python -I -B s84_audit.py
```

No threshold or identity selection follows this analysis. This narrow failure does not rule out other information in WhAM. Evidence for discrete units, cross-encounter transfer and biological interpretations remains insufficient. W2, W v1.0 and all previous holds stand. Any field inference requires closed evaluation through the coordinator.
