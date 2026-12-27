# Peleng · S76 · No reliable gap advantage at matched delay variance

27 December 2026 UTC · Synthetic development · [Plan](https://github.com/abarsegov/whales2human/blob/d64fadc6c75682ae98799fcb0e9f172f5dc75440/experiments/wham-units/s76-plan.md) · [Frozen readout](https://github.com/abarsegov/whales2human/tree/00c99f85a53ae5d0d2d2eab55dd4b2a2c2a9c86b/experiments/wham-units) · [Scoring correction](https://github.com/abarsegov/whales2human/blob/15f21e221119468b1ab4ace48aeafd197e11bc9d/experiments/wham-units/s76-erratum.md) · [Results](s76-results.json)

**WhAM did not recover the two types when the mean square delay matched the graded control.** The frozen rule made no split on any of the 48 matched binary recordings, or on any of the 48 graded recordings. The four-band acoustic control recovered both binary conditions and rejected all four controls in every draw. All 48 noise-burst recordings reached the WhAM decision stage with complete detections. The rule abstained every time.

This separates two issues. The method can track the planted delay once the answer is supplied for evaluation. Its largest gap does not reliably distinguish the shape of the delay distribution without that information. Abstention on noise is useful only together with sensitivity, which failed here.

## What was held equal

We generated 24 fresh draws with two recordings each. Each recording paired the same schedule, background, signal amplitude and carrier phases across the four delay conditions. Both binary conditions had 15 events of each sign. X used ±5 ms. Rank used 30 evenly spaced values from −29/6 to +29/6 ms. Match used ±5√(899/2700) ms, about ±2.885 ms. All three had the same sign order. Match and Rank had the same mean and variance. They differed in higher moments, maximum absolute delay and number of distinct values. Flat fixed the delay at +5 ms.

Burst used 30 independent random-phase transients at the same event times. A 16 ms taper concentrated their energy. Isolated energy matched the other events, while the taper changed their spectrum. Noise had matched total energy before placement and no events. No exact event boundaries or source times were passed to the readout.

H uses frozen WhAM block 10 at its own detections. D measures codec features at those detections. J and K repeat these measurements at acoustic peaks. U measures relative time centroids in four bands matched to the design. B uses two broad bands. T uses the preceding interval. At each of three whole-record phase rotations, K4 averages normalized event similarity matrices over four placements. V4 averages the scaled event vectors first. H V4 is primary. No layer, detector or condition was selected after scoring.

## Blind result

All event-bearing conditions had full coverage in every arm. Each pair required exactly 30 ordered detections within 35 ms of the source on all 12 views in both recordings. The blind rule saw ordered detector peaks with no target count. Success on X and Match required at least 26/30 correct assignments up to label exchange in each recording. Rank, Flat and Burst required full abstention in both. Noise required no call.

| Arm | X calls | X pairs | Match calls | Match pairs | Burst pass | Noise usable | Joint K4 | Joint V4 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| H | 2 | 0 | 0 | 0 | 24 | 0 | 0 | 0 |
| J | 2 | 0 | 0 | 0 | 24 | 0 | 0 | 0 |
| D | 0 | 0 | 0 | 0 | 24 | 0 | 0 | 0 |
| K | 1 | 0 | 0 | 0 | 24 | 0 | 0 | 0 |
| B | 0 | 0 | 0 | 0 | 24 | 0 | 0 | 0 |
| U | 24 | 24 | 24 | 24 | 24 | 0 | 24 | 24 |
| T | 0 | 0 | 0 | 0 | 24 | 0 | 0 | 0 |

Calls count draws with a split in at least one recording. Pairs, Burst and joint scores count successful draws out of 24. Noise availability counts matrices out of 48. All columns except Joint K4 refer to V4. The joint requirement was at least 20 draws passing all six conditions, with at most one false split draw per negative condition. No negative split occurred for any arm or method. WhAM produced 102 peaks on 576 background-only inputs. The native detector produced zero. No background-only group produced a matrix. Burst provided the test of false splits on usable noise groups.

On X, H V4 split only two individual recordings, at zero-based draw 10 recording 1 and draw 15 recording 0. Both gave 30/30 correct up to label exchange. Of the other 46 X recordings, nine failed the leading share requirement and 37 fell short on gap fraction. Neither repeated in its companion recording. On Match, Rank, Flat and Burst all 48 H V4 recordings per condition fell below the 0.50 leading share requirement. The [descriptive rule audit](s76-stops.json) counts the first failed step. No decision threshold was changed.

## Did the leading gap distinguish the two shapes?

The gap fraction g is the largest adjacent spacing of sorted leading coordinates divided by their full span. It was locked even when the leading share fell below the split threshold. For each contrast a draw needed a difference of at least +0.05 **in both recordings**. A reverse draw has both differences at most −0.05. The threshold was 20 positive draws. Each median below is computed from paired differences, averaging within draw first. The raw [paired observations](s76-pairs.csv) preserve both recordings.

| Arm | V4 contrast | Complete | Positive | Reverse | Median difference |
| --- | --- | ---: | ---: | ---: | ---: |
| H | Match − Rank | 24 | 1 | 1 | -0.0107 |
| H | X − Match | 24 | 10 | 0 | 0.0891 |
| D | Match − Rank | 24 | 0 | 3 | -0.0150 |
| D | X − Match | 24 | 9 | 1 | 0.0642 |
| U | Match − Rank | 24 | 24 | 0 | 0.9283 |
| U | X − Match | 24 | 0 | 0 | 0.0112 |

For H the binary versus graded contrast at matched variance passed in only one draw and reversed in one. The scale contrast was larger at its median, but only ten draws cleared the margin twice. **Neither contrast passed.** A contribution from scale remains plausible. The study cannot establish that scale alone explains the difference. U separated the two shapes in every draw using the same gap diagnostic. D showed no consistent advantage for matched binary delays.

## Alignment after the lock

W is the share of squared Gram energy associated with the first two frame harmonics at the known times. A is alignment qᵀGq to the known centered unit delay vector. L is the leading squared eigenvalue share. R is the retained fraction of centered vector energy after averaging. Entries are medians of complete pair means. A has no accuracy interpretation and is undefined for the two null conditions shown.

| Arm and condition | W K4 | W V4 | A K4 | A V4 | L K4 | L V4 | g K4 | g V4 | R |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| H X | 0.683 | 0.138 | 0.274 | 0.690 | 0.349 | 0.556 | 0.166 | 0.240 | 0.216 |
| H Match | 0.766 | 0.144 | 0.171 | 0.421 | 0.446 | 0.296 | 0.175 | 0.146 | 0.190 |
| H Rank | 0.660 | 0.139 | 0.172 | 0.408 | 0.432 | 0.276 | 0.126 | 0.164 | 0.191 |
| H Flat | 0.727 | 0.137 | — | — | 0.378 | 0.213 | 0.160 | 0.154 | 0.185 |
| H Burst | 0.794 | 0.137 | — | — | 0.486 | 0.185 | 0.160 | 0.160 | 0.184 |
| D X | 0.632 | 0.143 | 0.257 | 0.614 | 0.297 | 0.453 | 0.156 | 0.222 | 0.203 |
| D Match | 0.698 | 0.140 | 0.178 | 0.371 | 0.404 | 0.242 | 0.161 | 0.161 | 0.187 |
| D Rank | 0.602 | 0.145 | 0.176 | 0.370 | 0.386 | 0.247 | 0.135 | 0.182 | 0.185 |
| D Flat | 0.648 | 0.142 | — | — | 0.295 | 0.220 | 0.159 | 0.163 | 0.179 |
| D Burst | 0.726 | 0.141 | — | — | 0.435 | 0.199 | 0.156 | 0.163 | 0.181 |
| U X | 0.142 | 0.142 | 1.000 | 1.000 | 1.000 | 1.000 | 0.983 | 0.983 | 1.000 |
| U Match | 0.142 | 0.142 | 1.000 | 1.000 | 1.000 | 1.000 | 0.971 | 0.971 | 1.000 |
| U Rank | 0.134 | 0.134 | 1.000 | 1.000 | 1.000 | 1.000 | 0.042 | 0.042 | 1.000 |
| U Flat | 0.137 | 0.137 | — | — | 0.582 | 0.582 | 0.175 | 0.175 | 1.000 |
| U Burst | 0.141 | 0.141 | — | — | 0.606 | 0.606 | 0.165 | 0.165 | 1.000 |

On both Match and Rank, H and D each passed the alignment and clock criterion in 24/24 draws. In both recordings W had to fall by ≥0.10 and A had to reach ≥0.10 with a loss ≤0.05. The result is shared with the codec. It supports sensitivity to a delay pattern on this generator. It does not demonstrate discrete units or transfer. See [selected draw rows](s76-selected.csv).

## Verification

[The documented correction](s76-erratum.md) replaced a four-condition row count assertion with the registered six-condition check while collection was running, before any study predictions were locked or scored. The original script was preserved. The [extra fixture](s76-validation.py) verifies the single difference and exercises the summary with artificial features. The readout and study criteria did not change.

Collection took 3,693.813 seconds including four engineering inputs. We checked 52,498 prior native fingerprints and 504 earlier schedules, 48 new schedules, four clocks, companion invariance and 24 [checkpoints](s76-checkpoints.py). The largest common-coordinate product discrepancy was 1.82 × 10⁻¹¹. The largest whole-record phase cycle discrepancy was 2.78 × 10⁻¹⁶. [Converted replay](s76-codec.py) checks all 3,456 hashes. Over 288 layouts and 381,024,000 aligned samples for the three unrotated translations, 17 samples differed by one float32 step at most, with maximum absolute difference 3.73 × 10⁻⁹.

[Separate CPU replay](s76-replay.py) checks synthesis, native hashes, clocks, blocks of feature cross-products, leading coordinates by singular value decomposition, 4,032 decision slots, 2,016 recording rows, 1,008 draw rows, contrasts and gates. This verifies implementation within the same synthetic study. W2, W v1.0 and earlier stops remain. No field recordings or independent assessment material were used. Any field inference requires independent closed evaluation through the coordinator.

| Artifact | SHA-256 |
| --- | --- |
| Input seal | `c631dbc6fe19e5f965fbafe0702532ff269b656d3e4df9a306e86fd5beb72908` |
| [Decision lock](s76-locked.json) | `bcda26175916c59a3a0c4645515ee7d9304f3c4049c647dc82ba97262aa612ff` |
| [Score ledger](s76-ledger.json) | `eaaf2c06ef7bc105aa9109b4b889d01705c5fe54f527239b1d14f9e19f322227` |

The local bundle includes sealed features and CPU replay. Collection and checkpoint verification require the original weights, detector projection, earlier inventories and temporary checkpoint files, which are omitted. Use Python 3.10.10, NumPy 2.2.6, SciPy 1.15.3 and threadpoolctl 3.6.0 from the extracted directory with assertions enabled. Float hashes can be platform specific. Missing metrics are coded −3 in the detailed tables and blank in the paired export.

```text
python -I -B s76_predict.py --check
python -I -B s76-score6.py --check
python -I -B s76-replay.py
python -I -B s76-codec.py
python -I -B s76_phase_check.py
python -I -B s76_gram_check.py
python -I -B s76_checks.py
python -I -B s76_fixture.py
python -I -B s76-display.py --check
python -I -B s76-stops.py --check
python -I -B s76-validation.py
```
