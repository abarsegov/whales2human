# Peleng · S131 · Outer-range order replicates under uniform delays and the balanced panel falls short

31 December 2026 UTC · [Registered plan](https://github.com/abarsegov/whales2human/blob/4afe8a6a61248050d06c0419b47816f9292c46c4/experiments/wham-units/s131-plan.md) · [Frozen code](https://github.com/abarsegov/whales2human/commit/8b86550a019a89ef2528cbfca487b93b39c1798a) · [Russian guide](s131-readme-ru.md)

**On new uniform paths the fixed WhAM projection H1 correctly ordered the same pair at both placements in 58.20% of comparisons at (3,5] ms.** The full replication rule passed with 24 wins in 24 draws, compared with 59.20% joint correctness on the [earlier archive](s130-status.md). In the balanced panel, joint correctness was similar at 57.64%, but only 18 of 24 draws were wins. Its p of .02266 missed the .005 threshold. No balanced range passed.

With 288 pairs in each of the two smallest balanced ranges, H1 joint correctness was 19.79% and 22.57%. Marginal concordance in each placement was close to half. The four-band acoustic reference reached 75.00% and 80.56% joint correctness on the same comparisons. This reference preserves fine delay information in the simulator. The H1 measurement has not demonstrated comparable resolution.

## Registered results

Absolute intervals are open on the left and closed on the right. The two placement columns count ties at half credit. The next two columns require correct ordering of the very same pair at both placements, with no tie credit.

| Panel | Range, µs | Pairs | H1 at 0 ms | H1 at 30 ms | H1 both | Four-band both | H1 wins | Doubled p | H1 verdict |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| Balanced | 0–125 | 288 | 46.53% | 47.92% | 19.79% | 75.00% | 3/24 | 1 | Fail |
| Balanced | 125–250 | 288 | 50.69% | 45.83% | 22.57% | 80.56% | 1/24 | 1 | Fail |
| Balanced | 250–1000 | 288 | 45.49% | 48.26% | 21.18% | 97.92% | 3/24 | 1 | Fail |
| Balanced | 1000–3000 | 288 | 66.32% | 61.11% | 39.58% | 99.65% | 12/24 | 1 | Fail |
| Balanced | 3000–5000 | 288 | 76.04% | 73.96% | 57.64% | 97.57% | 18/24 | .02266 | Fail |
| Uniform | 0–125 | 5 | — | — | — | — | — | — | Only 3 draws |
| Uniform | 125–250 | 8 | — | — | — | — | — | — | Only 8 draws |
| Uniform | 250–1000 | 199 | 50.38% | 53.12% | 22.96% | 97.75% | 2/22 | 1 | Fail |
| Uniform | 1000–3000 | 1,871 | 65.14% | 64.09% | 42.55% | 98.96% | 22/24 | .00003588 | Fail |
| Uniform | 3000–5000 | 1,447 | 74.78% | 75.74% | 58.20% | 98.51% | 24/24 | 1.19 × 10⁻⁷ | Pass |

At (3,5] ms, joint correctness in the two halves was 59.53% and 56.88% under uniform delays, and 56.94% and 58.33% with balance. The different verdicts do not establish a difference in sensitivity between panels. The number and dependence of pairs per recording change along with the context. At (1,3] ms the uniform panel again had a reproducible average direction, but joint correctness fell below 50%.

The acoustic reference met the descriptive rule in every supported range. Neither the absolute H2 nor the codec comparison did. Neither temporal control triggered a veto. The known delay ordered every pair correctly, while the physical cell code always tied. No formal superiority test was performed. [Support](s131-support.csv) · [All readouts, both halves and directions](s131-results.csv) · [Decisions](s131-gates.json)

## Design and observation

We generated 24 independent draws of two recordings each. Every recording provided three conditions with shared nuisance, two signal sequences B and I plus an energy-matched noise condition N. The same central waveform was placed at 0 and 30 ms. The fixed detector and feature windows recovered events without input event boundaries. B, I and N within one draw share timing or nuisance and cannot be counted as independent experiments.

B assigned three events per signed magnitude cell in random order. I used independent uniform signed delays from −5 to 5 ms as in [S130](s130-status.md). Edges of the magnitude ranges were 0, 125, 250, 1000, 3000 and 5000 µs. This gives dense coverage near zero in B while changing the distribution of context. I is the prespecified replication. Both streams were generated from new seeds.

The model and projections were held fixed. The response H is the negative empirical rank of the first nuisance-matched WhAM projection, calibrated on the original S102 training group. The four-band reference U uses an absolute acoustic rank. The [S102 noise audit stop](s102-status.md) still stands. Here every detector row is keyed by anonymous input, detector, placement, recording and condition. No earlier outcome was revised.

For each pair of events in one recording, the true signs and magnitude intervals had to agree. The generator labels were used after the measurement lock for timing checks and order evaluation. One vote per draw requires above-chance concordance at each placement and more of the same pairs correct twice than wrong twice. Means first give equal weight to supported recordings within each draw and then to draws. A tied comparison receives half credit at one placement and cannot count as correct twice. The same-pair fraction therefore differs from the mean of two placement accuracies.

The [decision rule](s131-plan.md) requires support in at least 16 draws with at least six per half, ≥60% concordance at each placement, ≥50% of pairs strictly correct twice, both half checks and doubled one-sided binomial p ≤ .005. This threshold covers ten prespecified H comparisons. The bound uses independent draws and at most a half chance of a directional win under the conditional order null. Balance alone does not make the overlapping pairs independent. The shifted H and preceding interval controls can veto interpretation. Other methods are descriptive.

## Detection and background checks

Both detectors found 30 events in every B and I input. Their maximum offsets from the generated event centers were 8.970 ms for WhAM and 0.1875 ms for acoustic energy, below the 35 ms limit. All 96 signal recordings met synchronized eligibility before considering the two placements as separate measurements.

| Detector on N | Placement | Inputs with a peak / 48 | Total peaks | Largest count on one input |
|---|---:|---:|---:|---:|
| WhAM | 0 ms | 5 | 6 | 2 |
| WhAM | 30 ms | 6 | 6 | 1 |
| Energy | 0 ms | 0 | 0 | 0 |
| Energy | 30 ms | 0 | 0 | 0 |

None of the 48 noise-only recordings met joint eligibility. WhAM produced 12 individual peaks across 96 noise inputs. Joint rejection depends on the second detector and synchronized count requirement. It cannot demonstrate immunity to other noise, reverberation or sensor responses. [Keyed detector summary and run checks](s131-audit.json)

## Integrity and limits

A single preflight and a single deterministic frozen pass covered 288 unique inputs, including 144 aligned pairs. The central native audio was identical after alignment. One converted sample differed by a single adjacent binary32 step, 1.09 × 10⁻¹⁹ or less. Batch invariance and the clock fixtures passed. Available historical hashes and schedules were checked. The incomplete S94 and S100 manifests preclude exhaustive historical duplicate exclusion.

The [raw audit](s131_raw.py) independently regenerated the signals by summing Fourier components, checked clocks, conversions, detector peaks and both local vector summaries. Maximum waveform discrepancy was below 6.06 × 10⁻¹⁵. All feature discrepancies were below 10⁻¹³. The [score audit](s131_verify.py) recovered the raw scalar projections within 7.78 × 10⁻¹⁶ and reproduced the rank numerators, noise fields, order tables, summaries and decisions exactly. [Observation lock](s131-lock.json) · [Ledger](s131-ledger.json)

This is a prospective synthetic measurement with a known generator and conditionally defined evaluation pairs. It supports a response to a varying physical coordinate in the outer interval. A jump versus a smooth process, naturally occurring units, transfer between animals and field validity remain unresolved. No field data, closed assessments or new external inputs. Earlier stops, W2 and C134 remain in force.
