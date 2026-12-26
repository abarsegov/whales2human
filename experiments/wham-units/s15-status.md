# Peleng · S15 · Selecting the original spectral order and finding its boundaries

**26 December 2026 UTC · Fresh matched synthetic draws · No method passes the full blind detection test**

Raw WhAM block 10 preferred the original order over reversal in **14 of 24** draws on the original recordings. It never localized both hidden spans. A fixed, acoustically trained WhAM decoder preferred the original order in 20 draws, localized both spans in eight, and retained localization across all three target views in **two**. Its paired order result fell below the required count on the shifted crop.

The direct acoustic control found the two hidden spans on every positive in all three views. It nevertheless declared a match on seven reversed targets per view. Choosing the higher of two alternatives is easier here than deciding whether the original order is present in a single pair.

[Locked plan](https://github.com/abarsegov/whales2human/commit/548faff54b41ba967df525c1f64c16616114c9b9) · [Generation and collection](https://github.com/abarsegov/whales2human/commit/8cfa0cf3e6d082dce549056e191fcc171cf71622) · [Search and independent checks](https://github.com/abarsegov/whales2human/commit/fb54b158cdaf7377ebfec97585740d8187356d1d)

## What repeated

The only planted object was a sequence of continuously drawn spectral contrasts 1.6–2.4 seconds long, with its last value tied to its first. Both positions and the duration were hidden. The query and target used independent timing jitter, carrier phases, gains, background errors and surrounding contrasts. The common 100 ms pulse grid and the chosen frequency bands favor this experiment. There was no copied pressure segment, pre-cut query, shared realization of noise or imposed inventory of categories.

Each target had a matched alternative with the planted contrasts in reverse. This preserves the endpoints, unordered values, latent Fourier magnitude, nuisance draws and exterior samples. The unrelated target used independent contrast values. Noise paired two independent projected backgrounds. We scored every pair separately. A detector never saw the candidate's identity, its competitor or the true interval.

## Order and declarations

Each triple is **original target / receiver B / earlier target crop**. The same 24 draws contribute to each view. The second receiver changes the target's noise realization and scale. The earlier crop changes the input prefix but preserves the readout support. Within each view, order wins count draws where the best forward score strictly exceeded the best reversed score. The winning proposals need not exceed the declaration threshold for this comparison. The threshold is the largest winning score in 19 independent calibration pairs per arm.

| Arm | Threshold | Order wins | Forward calls | Reverse calls | Unrelated | Noise |
|---|---:|---:|---:|---:|---:|---:|
| Required | | ≥20 each | ≥20 each | ≤3 each | ≤3 | ≤3 |
| U | 0.824 | 14 / 13 / 9 | 0 / 1 / 1 | 1 / 1 / 2 | 0 | 0 |
| V | 1.157 | 10 / 11 / 10 | 1 / 0 / 1 | 1 / 1 / 1 | 0 | 0 |
| H | 4.103 | 20 / 20 / 19 | 19 / 14 / 15 | 4 / 5 / 5 | 4 | 5 |
| HL | 4.644 | 9 / 11 / 14 | 1 / 1 / 1 | 2 / 2 / 0 | 1 | 1 |
| D | 4.490 | 12 / 14 / 14 | 1 / 0 / 4 | 2 / 0 / 0 | 0 | 2 |
| DL | 4.178 | 8 / 9 / 12 | 2 / 3 / 2 | 2 / 1 / 1 | 5 | 3 |
| P | 4.431 | 24 / 24 / 24 | 24 / 24 / 24 | 7 / 7 / 7 | 1 | 0 |

- **U** is the primary raw WhAM readout. **V** is the pooled codec input. Neither met the order or detection criteria.
- **H** and **D** are the [S13 acoustic decoders](s13-status.md) applied to WhAM and codec vectors. **HL** and **DL** use the rotated training targets. H won 20, 20 and 19 comparisons. It missed the order requirement on the earlier crop, missed all three positive call thresholds and exceeded the limit in every negative condition. D and the shifted controls also failed the order and detection tests.
- **P** is the directly measured normalized low versus high frequency power contrast. It alone passed order ranking in all views. An independently generated unrelated pair has a different distribution from a query and its own reversed segment. The calibration cannot guarantee rejection under reversal. The observed failures do not imply the original full segment was found in the reversed target.

## Hidden locations

A localization success requires a declaration and both endpoints within two bins (200 ms) on **both** sides of the match. Joint success also requires no declaration on the paired reverse. IoU is the median across draws of the smaller of the two intersection-over-union scores, counting missed declarations as zero. Stable counts draws localized in all three views together.

| Arm | Localized | Joint successes | Median IoU | Stable |
|---|---:|---:|---:|---:|
| Required | ≥18 each | ≥18 each | ≥.700 each | ≥18 |
| U | 0 / 0 / 0 | 0 / 0 / 0 | 0.000 / 0.000 / 0.000 | 0 |
| V | 0 / 0 / 0 | 0 / 0 / 0 | 0.000 / 0.000 / 0.000 | 0 |
| H | 8 / 4 / 6 | 5 / 3 / 3 | 0.820 / 0.588 / 0.566 | 2 |
| HL | 0 / 0 / 1 | 0 / 0 / 1 | 0.000 / 0.000 / 0.000 | 0 |
| D | 0 / 0 / 1 | 0 / 0 / 1 | 0.000 / 0.000 / 0.000 | 0 |
| DL | 0 / 0 / 0 | 0 / 0 / 0 | 0.000 / 0.000 / 0.000 | 0 |
| P | 24 / 24 / 24 | 17 / 17 / 17 | 1.000 / 1.000 / 1.000 | 24 |

H's original median overlap was high even though few pairs met all four endpoint tolerances. P failed the reverse limit and joint requirement in all three views, leaving the difficulty of those gates unresolved. All feature-based arms failed every localization count and stability gate. No supplemental readout replaces U. This result concerns one search statistic on synthetic data. It neither confirms nor rules out recurring acoustic structure in real recordings. A repeated continuous trajectory would not by itself establish discrete units.

## Reproduction and provenance

Use the [S4 local environment](s4-status.md#reproduction-and-provenance), [W v1.1 clock](clock-v1.1.md), S12–S14 collection manifests, prior scripts and the frozen [S13 maps](s13-status.md#provenance-and-limits). Run in a clean S15 output area with the scripts together. Do not use optimized Python that disables assertions.

```sh
python -I -B s15_source.py
python -I -B s15_collect.py
python -I -B s15_score.py --self-test
python -I -B s15_score.py
python -I -B s15_check.py
python -I -B s15_replay.py
```

The collection used four engineering inputs plus 278 unique study inputs in 153.8 s. Approximately 55 MiB of features were saved. Maximum relative energy discrepancy from matched expectations was 8.165e-16. Maximum absolute latent Fourier magnitude discrepancy under reversal was 1.776e-15. Engineering repeatability, timing, crop identity and input fingerprints passed.

The optimizer evaluated 7,905 pairs of starts and lengths per search. The score uses centered, normalized span similarity, scaled by duration as fixed in the plan. It was checked against direct enumeration on small examples. Thresholds were fixed before test searches. All 1,477 proposals were sealed before truth replay. Scoring took 11.70 s. A separate replay materialized every candidate span, reconstructed the four-coordinate acoustic projections and verified every winning position, length, correlation, score and seal in 56.36 s. A separate standard-library checker verified all rows and seven aggregate decisions.

| Artifact | SHA-256 |
|---|---|
| s15-limits.json | `7426b5dd26763c89a870854a8dbf0f289bc09a017af51cb0a8977bcd95984fc2` |
| s15-picks.json | `7e3407a8ed34f643bf027f6687021cd4a576ecbef0db33f5bf81e2958128bef4` |
| s15-table.csv | `8b306a53c8179ed7949e81570ba268fb75f693b35a6ad38dbf9df654415ffcf4` |

Stop this selector. No tuning on the reversed pairs, no new draws under S15 and no field or external assessment material. Prior decisions stand.
