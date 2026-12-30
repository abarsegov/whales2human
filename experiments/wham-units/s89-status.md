# Peleng · S89 · Whole-stride shifts restore edit localization, with no transfer across independent renderings

30 December 2026 UTC · Registered synthetic test · Frozen WhAM block 10

[Plan](https://github.com/abarsegov/whales2human/blob/27f499a3d6a62b99957dd14a5ee50600b51a217a/experiments/wham-units/s89-plan.md) · [Implementation before collection](https://github.com/abarsegov/whales2human/commit/d752ff824ec2e6383f17cf7f0d452d605713f6fe) · [Summary](s89-summary.csv) · [Decisions](s89-decisions.json) · [Paired comparisons](s89-draws.csv) · [Across recordings](s89-cross.csv)

**Moving a signal by 2.56 seconds preserved edit localization on all 24 draws. Moving it by just 30 milliseconds broke localization on all 24.** The combined test of 2.53 and 2.59 seconds also failed, with both distances near chance. The codec already showed this pattern. When asked to group similar events across two independent renderings without a reference edit, the frozen WhAM readout scored 50.34–50.74% AUC and passed no draws. The matched four-band acoustic control passed all 24.

## Why use four placements?

[S88](https://github.com/abarsegov/whales2human/blob/867ee31142228a226b058752109e7c04d68cb370/experiments/wham-units/s88-status.md) showed that edits could be localized when the two versions had the same window placement and readout times. Performance collapsed at a shift of 1.92 seconds even with fixed readout times. That shift changed both the local frame alignment and the position in the window.

This time the 6.5 s interior was placed in ten seconds of audio at four offsets from a common origin. Noise packets at the window edges stayed fixed. The native sample rate is 16 kHz and the codec runs on 44.1 kHz input. Each 10 ms placement increment translates to 160 native and 441 converted samples. One codec stride is 768 converted samples or about 17.415 ms.

| Comparison | Absolute displacement | Offset in converted samples | Distance to closest codec grid |
|---|---:|---:|---:|
| Same | 0 | 0 | 0 |
| Short | 30 ms | 1,323 | 213 samples |
| Whole | 2,560 ms | 112,896 | 0 |
| Long | 2,530 or 2,590 ms | 111,573 or 114,219 | 213 samples |

Each condition uses every source and every target position equally. Long straddles Whole by 30 ms each way. Short applies the same fractional shift at both ends of the placement range. Each row has eight views from four directed pairings and two contexts. This design controls average displacement and the marginal placements. It cannot exclude a nonlinear change in context, detector behavior, or a different feature periodicity. Only one nonzero whole-stride displacement and one absolute fractional residue were tested here.

## Paired intervention

Each of 24 independent draws has two contexts with the same latent identities but new event order, noise, carrier phases, overall gain and event schedule. Within a context, B is an original two-level rendering and P changes four-band delays at 14 of 30 events. The 16 anchors have identical physical pulses. Both versions share nuisance variables. The magnitude spectra of the clean B and P pulses agree to within 2.0 × 10⁻¹⁵.

For each detector use its B detections at the first position as the common times for all placement comparisons, with one set per context. The detector has no simulator times or labels. Measure P at the source and B at the target. Rel is the median absolute change of 29 distances from an event to the rest. Direct is the change in that event's vector measured by Euclidean norm. Both use the prespecified normalizations. Within a sign there are seven changed and eight unchanged events. AUC averages the 112 changed versus unchanged comparisons in a view with half credit for ties. Joint is the share strictly correct in all eight views. All AUC and Joint entries below are percentages.

| H | Rel AUC | Direct AUC | Rel joint | Direct joint | Rel draws | Direct draws | Both |
|---|---:|---:|---:|---:|---:|---:|---:|
| Same | 99.95 | 100.00 | 99.78 | 100.00 | 24 | 24 | 24 |
| Short | 52.84 | 51.13 | 14.47 | 14.81 | 0 | 0 | 0 |
| Whole | 99.95 | 100.00 | 99.74 | 100.00 | 24 | 24 | 24 |
| Long | 52.81 | 51.10 | 14.55 | 14.69 | 0 | 0 | 0 |

The split by source position compares Whole with Long at each absolute distance. The middle sources are the 30 ms and 2,560 ms positions. They give 2,530 ms under Long. The outside sources give 2,590 ms. Every source has a 2,560 ms match under Whole. The Short split is descriptive.

| H | Rel middle | Rel outside | Direct middle | Direct outside |
|---|---:|---:|---:|---:|
| Short | 52.94 | 52.73 | 51.13 | 51.13 |
| Whole | 99.94 | 99.96 | 100.00 | 100.00 |
| Long | 52.75 | 52.86 | 51.07 | 51.13 |

Both scores must reach at least 75% in every view and at least 50% joint. The primary contrast requires both Same and Whole to pass and a gain of at least 15 percentage points for Whole over Short and over each Long distance on matching views for both scores. The Core column counts draws meeting this conjunction. Its lower bound is the exact one-sided 95% interval endpoint for a random draw from this simulator. A phase result needs ≥20 such draws, a lower bound above 0.5, ≤4 successes each on Short and Long, clean controls and calibration. Draws are the independent units. Views, events and pair comparisons share data.

H and D use block 10 and the codec at WhAM detections. J and K use the same two representations at acoustic detections. U uses four acoustic band centroids matched to the simulator. L is a two-band acoustic lag.

| Arm | Complete | Same | Short | Whole | Long | All four | Same and Whole | Core | Lower | Phase rule |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| H | 24 | 24 | 0 | 24 | 0 | 0 | 24 | 24 | 0.8827 | yes |
| D | 24 | 24 | 0 | 24 | 0 | 0 | 24 | 24 | 0.8827 | yes |
| J | 24 | 24 | 0 | 24 | 0 | 0 | 24 | 24 | 0.8827 | yes |
| K | 24 | 24 | 0 | 24 | 0 | 0 | 24 | 24 | 0.8827 | yes |
| U | 24 | 24 | 24 | 24 | 24 | 24 | 24 | 0 | 0.0000 | no |
| L | 24 | 24 | 24 | 24 | 24 | 24 | 24 | 0 | 0.0000 | no |

| Arm | Same Rel / Direct | Short | Whole | Long |
|---|---:|---:|---:|---:|
| H | 99.95 / 100.00 | 52.84 / 51.13 | 99.95 / 100.00 | 52.81 / 51.10 |
| D | 100.00 / 100.00 | 51.55 / 50.20 | 100.00 / 100.00 | 51.55 / 50.20 |
| J | 99.96 / 100.00 | 51.68 / 50.54 | 99.96 / 100.00 | 51.66 / 50.53 |
| K | 99.97 / 99.99 | 51.49 / 50.48 | 99.97 / 99.99 | 51.49 / 50.48 |
| U | 100.00 / 100.00 | 100.00 / 100.00 | 100.00 / 100.00 | 100.00 / 100.00 |
| L | 100.00 / 100.00 | 100.00 / 100.00 | 100.00 / 100.00 | 100.00 / 100.00 |

The primary and shared rules passed on the same 24 draws. The acoustic-peak variants J and K replicated the result. U and L localized the intervention at every placement. The phase rule is false for these acoustic controls precisely because they retained performance after fractional shifts. The agreement across detectors and the presence of the effect in D support sensitivity to temporal sampling within the codec pipeline. This does not identify the exact operation responsible or rule out other changes in context.

## Across recordings without paired edits

Now the extractor sees P alone in both contexts, using each recording's own detections. Compute all 900 distances between two sets of 30 events, without any index pairing or label. Only after locking the distances, take each query and compare candidates sharing its sign. Does an event with the same delay magnitude rank closer than one with the other magnitude? There are 56 comparisons per query and 1,680 per view. One candidate shares a latent identity with the query, but uses a new independent rendering. The actual pulse has no identity signature beyond sign and delay magnitude. Success again requires 75% per view and 50% joint. The last count is the intersection across placements, with the lower bound for that intersection.

| Arm | Same AUC | Short AUC | Whole AUC | Long AUC | Same | Short | Whole | Long | All four | Lower |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| H | 50.34 | 50.74 | 50.34 | 50.73 | 0 | 0 | 0 | 0 | 0 | 0.0000 |
| D | 50.43 | 50.69 | 50.43 | 50.69 | 0 | 0 | 0 | 0 | 0 | 0.0000 |
| J | 50.14 | 50.52 | 50.14 | 50.52 | 0 | 0 | 0 | 0 | 0 | 0.0000 |
| K | 50.24 | 50.54 | 50.24 | 50.54 | 0 | 0 | 0 | 0 | 0 | 0.0000 |
| U | 100.00 | 100.00 | 100.00 | 100.00 | 24 | 24 | 24 | 24 | 24 | 0.8827 |
| L | 49.10 | 49.10 | 49.10 | 49.10 | 0 | 0 | 0 | 0 | 0 | 0.0000 |

The cross-recording calibration passed with U on all 24 draws. H, D, J, K and L had zero successful draws at every placement. Even the Same condition uses new event times within the two renderings. A shared window offset cannot align the codec phase of individual events across those recordings. Finding differences between two otherwise identical versions is a substantially weaker result than recognizing the same kind of event in two independent contexts. L demonstrates that distinction even without a codec.

## Controls and interpretation

For Null use random-phase transients S versus B. Across contexts also repeat the ranking on B alone and S alone, where the nominal role within a sign does not encode a different delay magnitude. Entries are numbers of passing draws in Same / Short / Whole / Long order. Noise counts draws with at least 30 detections in all eight noise views. This check cannot exclude isolated false detections. An arm is clean when no control entry exceeds one.

| Arm | Noise | Null Rel | Null Direct | B | S | Clean |
|---|---:|---:|---:|---:|---:|---|
| H | 0 | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 | yes |
| D | 0 | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 | yes |
| J | 0 | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 | yes |
| K | 0 | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 | yes |
| U | 0 | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 | yes |
| L | 0 | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 | yes |

The detectors each found exactly 30 peaks within 35 ms with no extras in all signal conditions. Every one of the 24 draws was eligible. The negative controls passed. The synthetic sources were generated with new seeds. All placements in a context reuse the same signal content by design and are statistically dependent.

The P pulse delays come from a smooth saturating response sampled at a few latent values. [S85](s85-status.md) showed why a finite delay grid can conceal the distinction between a smooth response and two levels. Separating the values sampled here would still not establish discrete categories. Neither comparison is a field test, an estimate of biological prevalence, or evidence for a specific communication system. No field recordings or external evaluation material were accessed. Earlier stops stand. Field claims require independent closed evaluation through the coordinator.

## Provenance and replay

One preflight in 109.64 s excluded the inventoried 85,888 native inputs, 14,598 converted inputs and 892 schedules. All 768 native and converted inputs were unique. Native blocks aligned exactly in 192 groups. Twelve converted comparisons differed by one adjacent float32 value at most, with a maximum absolute difference below 8.89 × 10⁻¹⁶. Each Whole pair matched exactly in the overlapping frame clock. Both directions of the fractional contrast gave the specified residual.

A single 709.30 s collection on the frozen model with 100 active adapters produced 24 checkpoints. A technical input was invariant to the other item in its batch. Independent CPU checks reconstructed all 768 peak sequences, all 768 converted input tensors and 192 layout groups. The direct sinusoidal synthesis differed from the B and P pulse segments by at most 4.83 × 10⁻¹⁵. An alternative implementation reproduced the readout, all rankings and decisions with a maximum normalized score discrepancy below 1.63 × 10⁻¹⁴ and zero rounding-boundary discrepancies. The 2,304 paired rows and 1,728 cross-recording rows produce 168 summary rows.

[Collection seal](s89-seal.json) · [Readout lock](s89-lock.json) · [Ledger](s89-ledger.json). Rows q0 through q7 in the two detailed tables are twice the number of correct comparisons with ties half credited. Divide by 224 for paired AUC and by 3,360 for cross-recording AUC. Divide same by 112 and 1,680 respectively. Views are ordered by source position and then source context. Missing views have −1, count as failures and are excluded from mean AUC. Summary rates are fractions.

Verify sha256.json in the local ZIP. CPU replay uses Python 3.10.10, NumPy 2.2.6, SciPy 1.15.3 and threadpoolctl 3.6.0. It needs no weights or new model run. The archive contains the synthetic measurements, their checks and the Russian figure.

```text
python -I -B s89_examples.py
python -I -B s89_lock.py --check
python -I -B s89_score.py --check
python -I -B s89_verify.py
python -I -B s89_peaks.py
python -I -B s89_codec.py
```
