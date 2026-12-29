# Peleng · S82 · What did projection lose?

29 December 2026 UTC · Retrospective synthetic development

[Plan before the new calculations](https://github.com/abarsegov/whales2human/blob/8d5b3dab967a6e80604f5d7ca469717c0330359a/experiments/wham-units/s82-plan.md) · [Frozen code](https://github.com/abarsegov/whales2human/commit/a15af83e2daf973f476bd5c61526b5dfb9349836) · [All panel summaries](s82-summary.csv) · [Decisions](s82-decisions.json)

**Using all distances did not recover reproducible local order.** WhAM passed the combined criterion on 0 of 24 pairs in each of four archived panels, on the leading axis and with all distances. The matched four-band control passed 24 of 24 in each panel with both readouts. The hypothesis that projection alone obscured a recoverable ordering failed its prespecified test.

This reuses S76, S78, S79 and S80. Earlier binary and axis results were known. The four panels have distinct generated inputs but share a simulator and research history. There is no new model collection, external evaluation or field evidence. [S81 stopped](s81-status.md) after an interrupted collection with no recoverable checkpoint. No S81 observation is included. S82 cannot answer what would have happened on that fresh panel.

## Why the local answer changed

Within each triple the axis selects the middle coordinate. Full geometry selects the event outside the longest side, using the same centered and pooled Gram matrix. Both rules are blind to true signs, event boundaries, condition and correspondence. A tie gives no credit. Full means the complete retained Gram matrix at detected events. Earlier detection and feature aggregation still apply.

For a linear delay, 910 triples have one sign and 3,150 have both. A recording needs 455 and 1,969 correct respectively. Both recordings in a draw must pass. Entries are medians of paired means on complete Rank pairs. There are 24 pairs per panel except 23 complete Rank pairs in S79 at WhAM peaks. Missing pairs count as failures.

| Panel | H V4 | Common / 910 | Mixed / 3150 | Total / 4060 | Ties | Compatible / 27405 |
| --- | --- | --- | --- | --- | --- | --- |
| 76 | axis | 404 | 1839 | 2226 | 0 | 100.0% |
| 76 | full | 440.5 | 1764 | 2210.75 | 0 | 36.7% |
| 78 | axis | 393.75 | 1843.5 | 2254.75 | 0 | 100.0% |
| 78 | full | 439.5 | 1783.75 | 2222 | 0 | 36.8% |
| 79 | axis | 411 | 1895.5 | 2332 | 0 | 100.0% |
| 79 | full | 454 | 1810.5 | 2262 | 0 | 37.3% |
| 80 | axis | 405.5 | 1909 | 2334.25 | 0 | 100.0% |
| 80 | full | 455.5 | 1785 | 2239.5 | 0 | 36.7% |

The same trade-off appeared four times. With full distances the median for common-sign triples rose while the median for mixed triples fell. Mixed triples are more numerous. The median paired change in total accuracy was negative in every panel. These are descriptive summaries, and separately aggregated medians need not add. Quartet compatibility asks whether all four triple decisions on four events can be explained by one linear order. An axis enforces such consistency on resolved triples. Only about 37% of Rank quartets were compatible for full H. This is a constraint on the readout. It is not a test for the existence of a biological axis.

## Reproducibility and comparison

Direct agreement counts identical resolved choices among 4,060 triples after aligning simulator IDs across recordings at evaluation. Required in the same draw are ≥2,030 on Rank and a gain of ≥406 over two-level Match. Each panel requires ≥20 draws passing both direct agreement and accuracy, plus ≥20 complete and ≤1 passing accuracy draw for each fictitious gradient on Match, Flat and Burst. All panels must pass separately.

| Panel | H V4 | Rank agree | Match agree | Median paired difference | Accuracy | Direct | Both |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 76 | axis | 1813.5 | 1682.5 | 59.5 | 0 | 0 | 0 |
| 76 | full | 1818 | 1506.5 | 291.5 | 0 | 0 | 0 |
| 78 | axis | 1790 | 1662 | 126.5 | 0 | 1 | 0 |
| 78 | full | 1790 | 1521.5 | 326 | 0 | 0 | 0 |
| 79 | axis | 1870 | 1792.5 | -3 | 0 | 1 | 0 |
| 79 | full | 1841 | 1549.5 | 253 | 0 | 0 | 0 |
| 80 | axis | 1899.5 | 1744.5 | 108.5 | 0 | 3 | 0 |
| 80 | full | 1796 | 1547 | 226 | 0 | 0 | 0 |

The larger Rank minus Match differences under full geometry can be misleading. In each panel the median agreement on Match fell. On Rank the median increased only slightly in S76, stayed level in S78 and decreased in S79 and S80. The stronger contrast does not establish reliable agreement on the gradient.

Changes below are full minus axis on the same Rank draws with complete Match. The last column requires both full tests and gains ≥203 in each quantity per draw. Each sign column counts positive and negative differences in that order.

| Panel | Complete | Correct change | Positive / negative | Agreement change | Positive / negative | With margin |
| --- | --- | --- | --- | --- | --- | --- |
| 76 | 24 | -17.25 | 10 / 14 | 9.5 | 12 / 12 | 0 |
| 78 | 24 | -73.75 | 10 / 14 | -37 | 11 / 13 | 0 |
| 79 | 23 | -55 | 6 / 17 | -73 | 9 / 14 | 0 |
| 80 | 24 | -78.25 | 9 / 15 | -124 | 9 / 15 | 0 |

All calibration checks passed. Neither B nor T passed both tests in any draw in either mode. The codec D passed once on the S79 axis and never with full geometry in V4. With acoustic peaks J had no combined passes and K had one axis pass in S76. In K4 only U had combined passes. No readout passed an accuracy test on any common fictitious gradient. Noise provided no usable matrix. These outcomes distinguish failure to recover a positive case from a correct refusal on a negative. They do not rank models by population performance.

## S80 intervention replay

[Detailed medians](s82-geometry.json) · [336 paired contrasts](s82-contrasts.csv) · [Earlier binary results](https://github.com/abarsegov/whales2human/blob/465484ae384a01072cc88b06bbc327596be7f6e8/experiments/wham-units/s80-status.md)

The additional test uses S80 only. Reverse keeps every sign but changes the middle identity for all mixed triples. RPhase and RBack individually change phase and background. Each pair must clear accuracy and direct thresholds across all four conditions. All rows use full geometry V4 and all 24 pairs were complete for these four conditions. Opposite is the mixed count scored against the alternate magnitude assignment. Agreement is between recordings.

| Stream | Condition | Common | Mixed | Opposite | Agreement | Compatible | Accuracy passes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| H | Rank | 455.5 | 1785 | 749.5 | 1796 | 36.7% | 0 |
| H | Reverse | 451.75 | 1772 | 758.75 | 1828 | 36.6% | 0 |
| H | RPhase | 457 | 1782.75 | 745.25 | 1810 | 36.4% | 0 |
| H | RBack | 451.75 | 1779 | 745.25 | 1805.5 | 36.3% | 0 |
| D | Rank | 401.25 | 1658.5 | 790 | 1665 | 34.2% | 0 |
| D | Reverse | 397 | 1644.75 | 810.75 | 1685 | 34.0% | 0 |
| D | RPhase | 401 | 1654 | 795.5 | 1685 | 34.0% | 0 |
| D | RBack | 396 | 1638.5 | 783 | 1689.5 | 34.4% | 0 |
| U | Rank | 910 | 3150 | 0 | 4060 | 100.0% | 24 |
| U | Reverse | 910 | 3150 | 0 | 4060 | 100.0% | 24 |
| U | RPhase | 910 | 3150 | 0 | 4060 | 100.0% | 24 |
| U | RBack | 910 | 3150 | 0 | 4060 | 100.0% | 24 |

| Stream | Changed | Stable | All four | Direct | Both | Correct gain | Agreement gain | Margin |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| H | 950.75 | 260 | 0 | 0 | 0 | -73.6875 | -103.375 | 0 |
| D | 815.75 | 186 | 0 | 0 | 0 | -52.8125 | -18.25 | 0 |
| U | 3150 | 910 | 24 | 24 | 24 | 0 | 0 | 0 |

Changed and Stable count answers correct on both Rank and Reverse for mixed and common-sign triples, respectively. Gains use the mean across the four linear conditions within each draw, then the median across draws. H had a negative change in correctness in 19 draws and a negative agreement change in 18. Control gates passed. The archived binary rule was unchanged. H abstained on planted binary inputs. U split the steep continuous Sharp case on 24 of 24 draws. Neither local agreement nor sign recovery warrants a discrete discovery.

## Audit and replay

Before measuring outcomes, [the lock](s82-bound.json) bound 26,208 anonymous slots, four archived locks and the new code. There were 22,464 distinct native input hashes and 192 distinct event schedules. Recreated S80 coordinates matched within 10⁻¹⁰ and the common-case projected answers and coverage reproduced the archived tables. [Panel ledger](s82-ledger.json) and [intervention ledger](s82-geometry-ledger.json) bind the outputs. Independent spectral factorization and permutation checks covered 10,740 eligible matrices for the common conditions and 7,374 for the additional S80 analysis, which overlaps the first count. All 13,440 common rows, 112 summary rows, 8,064 S80 recording rows, 4,032 S80 pair rows and 336 S80 contrasts passed verification.

| File | SHA-256 |
| --- | --- |
| s82-bound.json | `c30e4dd6f1ad9fecd64764617d97b7d53a36945d7ca8c24ee06150605bcfa81e` |
| s82-ledger.json | `1d2c6a04b38315382ec8fe9cb2393afafc469e919015c83612a029d7995c4f40` |
| s82-geometry-ledger.json | `e60c2642764802885eb7cb386413fd0506a88bc5f36241419501c5b5da05a66b` |

The separate local archive starts with the four sealed prediction files, archived coverage and generator metadata. It contains the tables, code and manifests for CPU replay. It omits model weights, raw recordings, feature banks and historical runtimes. The public summary alone does not reproduce extraction. Verify sha256.json after extraction. The reference environment was Python 3.10.10, NumPy 2.2.6, SciPy 1.15.3 and threadpoolctl 3.6.0. Keep assertions enabled.

```text
python -I -B s82_examples.py
python -I -B s82_lock.py --check
python -I -B s82_panels.py --check
python -I -B s82_intervention.py --check
python -I -B s82_verify.py
python -I -B s82_reference.py
```

Stop S82 without changing the rule or selecting a favorable subset. The result concerns a specific local decision on synthetic delays. Other representational information remains possible. W2, W v1.0 and prior holds stand. Any claim about sperm whale acoustics requires separate closed evaluation through the coordinator.
