# Peleng · S17 · Spectral tracking survives changed carrier frequencies and irregular pulses

**26 December 2026 UTC · Synthetic transfer · H passes the locked spectral criterion in all four conditions**

The same **21 of 24 draws** met the WhAM decoder criterion in every combination of timing and carrier frequency. The pooled codec decoder did so on zero draws. Changing the pulse spacing reduced WhAM's correlations on nearly every draw, even though most stayed above the required thresholds.

This extends the [S13 result](s13-status.md) for an acoustically supervised readout of frozen block 10. It does not show that a detector can identify unlabeled units. These signals have independent spectral marks and no planted recurring categories.

[Locked plan](https://github.com/abarsegov/whales2human/commit/2d6f379158e71f102547c2a49de3a10caa638200) · [Source and collector](https://github.com/abarsegov/whales2human/commit/868b79f90834be9aa6e04afbdf51fba40688adc1) · [Scoring and replay](https://github.com/abarsegov/whales2human/commit/de833c40d6897041311f3899c90b49ab1dc0f87b)

## What changed

Each draw used the same 110 spectral contrasts, carrier phases and gain at two carrier pairs and two timing patterns. Frequencies moved from 2700 and 6800 Hz to 3150 and 6350 Hz, keeping both in the original outer bands. Grid inputs have one jittered pulse per 100 ms bin. Irregular inputs have 50–150 ms gaps constrained to span 109 nominal intervals. In their four-second readouts, 2–8 of 40 bins contained no pulse center (median 5). No bins were removed.

For each combination we rendered an original balance of spectral energy and a swapped balance with the same timings, phases and background. We also evaluated the original minus swapped **tracks**, comparing that difference to the corresponding difference in measured spectral contrast P. This paired comparison is an intervention available in simulation. It would not be available from a single field recording.

## Decisions

H is the fixed WhAM spectral decoder. D is the corresponding pooled codec decoder. Each uses the original [S13 coefficients](s13-status.md#provenance-and-limits), including a separate control map trained with the spectral targets rotated by twelve windows. Each success requires the signed Pearson correlation with P to reach .50 and exceed the corresponding control by at least .20. All counts are out of 24. Joint means all three successes within the draw.

| Arm | Condition | Original | Swapped | Difference | Joint |
|---|---|---:|---:|---:|---:|
| H | Grid, original | 24 | 24 | 24 | 24 |
| H | Grid, shifted | 24 | 23 | 23 | 22 |
| H | Irregular, original | 22 | 24 | 24 | 22 |
| H | Irregular, shifted | 23 | 24 | 24 | 23 |
| D | Grid, original | 8 | 6 | 4 | 1 |
| D | Grid, shifted | 7 | 7 | 9 | 2 |
| D | Irregular, original | 3 | 1 | 2 | 0 |
| D | Irregular, shifted | 1 | 2 | 9 | 0 |

The rule requires at least 20 joint successes per condition and at least 18 on the same draws across all four. H passes both. D fails both. Neither arm met the tracking criterion on any residual-only noise record under either timing pattern. These are descriptive noise measurements, not false discovery rates for structural units.

## Correlations

Each cell lists the median aligned correlation, median rotated-control correlation and median paired gain. The three medians are computed separately.

| Arm | Condition | Original r / control / gain | Swapped r / control / gain | Difference r / control / gain |
|---|---|---:|---:|---:|
| H | Grid, original | 0.847 / 0.312 / 0.520 | 0.851 / 0.321 / 0.540 | 0.944 / 0.540 / 0.405 |
| H | Grid, shifted | 0.813 / 0.300 / 0.484 | 0.785 / 0.332 / 0.486 | 0.920 / 0.557 / 0.391 |
| H | Irregular, original | 0.745 / 0.254 / 0.476 | 0.727 / 0.249 / 0.488 | 0.886 / 0.474 / 0.391 |
| H | Irregular, shifted | 0.731 / 0.283 / 0.497 | 0.731 / 0.283 / 0.472 | 0.877 / 0.523 / 0.371 |
| D | Grid, original | 0.620 / 0.466 / 0.138 | 0.627 / 0.477 / 0.144 | 0.833 / 0.714 / 0.108 |
| D | Grid, shifted | 0.567 / 0.414 / 0.111 | 0.489 / 0.319 / 0.145 | 0.811 / 0.645 / 0.122 |
| D | Irregular, original | 0.464 / 0.368 / 0.084 | 0.490 / 0.416 / 0.119 | 0.775 / 0.643 / 0.149 |
| D | Irregular, shifted | 0.473 / 0.338 / 0.097 | 0.431 / 0.278 / 0.158 | 0.736 / 0.525 / 0.179 |

The codec retained spectral information. For example, on the grid at the original frequencies the median difference correlation was 0.833 for D. Its rotated control also reached 0.714, leaving a median within-draw gain of 0.108. The control is imperfect because shifting training targets need not remove every dependence. Different dimensions and temporal context also limit claims about which operation inside WhAM contributed.

## Paired sensitivity

Changes below are paired differences in **difference-track correlation** under each perturbation. A negative number means less agreement with the direct measurement. The count is the number of strictly negative changes across the 24 matched draws. No test was selected on the basis of these results.

| Perturbation | H median change | H decreased | D median change | D decreased |
|---|---:|---:|---:|---:|
| Shift frequencies on grid | -0.027 | 20/24 | -0.054 | 16/24 |
| Shift frequencies at irregular times | -0.012 | 17/24 | -0.047 | 15/24 |
| Irregular timing at original frequencies | -0.057 | 23/24 | -0.081 | 20/24 |
| Irregular timing at shifted frequencies | -0.045 | 24/24 | -0.092 | 20/24 |

Irregular timing produced larger median losses than the selected 450 Hz shifts. This comparison includes multiple changes in how a fixed time bin samples the pulse train. Some bins contain no center, some pulses straddle bin boundaries, and the projected background moves with the geometry. No particular one of those mechanisms is isolated. The phase and noise construction, frequency ranges, preprocessing and model clock remain highly controlled. No generalization to a hydrophone, animal or unseen frequency band is established.

## Reproduction

Use the [S4 layout and local weights](s4-status.md#reproduction-and-provenance), [W v1.1 clock](clock-v1.1.md), exact S13 map archive, S12 to S15 collection manifests and referenced scripts. Run with assertions enabled in a fresh S17 output area.

```sh
python -I -B s17_source.py
python -I -B s17_collect.py
python -I -B s17_score.py
python -I -B s17_check.py
python -I -B s17_effects.py
```

There were 240 unique study inputs and four engineering passes. The collector took 136.1 s and wrote about 48 MiB of features. Maximum relative discrepancy in full pulse-support energy was 7.363e-16. The scoring pass froze 960 scalar tracks before reading the acoustic comparison values and took 1.89 s. Replaying the full four-coordinate regressions verified the 672 rows and every decision. The second check verified the hashes, medians and all eight paired comparisons.

| Artifact | SHA-256 |
|---|---|
| Frozen s13-maps.npz | `e6ce16e0fb28158101671b45952b88fbf1a6813c9bf8c090bf6e7d49204fd4c4` |
| s17-tracks.npz | `997334713ca05d6fd76d6ceddc8fc93ca92a136772edd5e0c05b2610d551d14c` |
| s17-table.csv | `a363e18ac11f1fc1066874ae9b8318add3a063920d26dba36897df0251af0906` |

Close this test without tuning or advancing any field criterion. The independent unit was the draw. The original, swapped and difference scores share data. No natural audio or external assessment material was used. The [earlier limitations on unit discovery](s16-status.md) remain.
