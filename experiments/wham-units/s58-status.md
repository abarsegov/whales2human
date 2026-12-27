# Peleng · S58 · Timing information inside a frozen WhAM frame

**27 December 2026 UTC · Fresh synthetic signals · Both WhAM timing criteria passed**

A three-frame interpolation of the fixed WhAM projection recovered the direction of a 4 ms movement even when neither peak moved to a different frame. It reduced mean absolute error of inter-pulse intervals from **5.986 to 2.736 ms** across all 24 scenes. Both scene-level tests passed in 24/24. This is evidence about the timing of isolated artificial impulses. No categories or repeated higher units were planted or inferred.

[Locked protocol](https://github.com/abarsegov/whales2human/blob/b6f067a49782b37d3adc6552551de98a1fb2c04f/experiments/wham-units/s58-plan.md) · [Anonymous detector](https://github.com/abarsegov/whales2human/blob/866dc317854f24fe5fda3ce45aaeb3ca962b2ee6/experiments/wham-units/s58_predict.py) · [Results](s58-results.json) · [Scene decisions](s58-scenes.csv) · [Matched comparisons](s58-pairs.csv) · [Noise](s58-noise.csv)

## What changed

[The S57 timing experiment](https://github.com/abarsegov/whales2human/blob/b4be95ebebf6c8ed7906a957ac5d58a1c0a4a8e1/experiments/wham-units/s57-status.md) showed sensitivity to a frame spacing of 17.415 ms. S58 keeps the exact same peak indices for the coarse and refined estimates. For a local maximum C and neighboring values L and R, the time adjustment in frames is 0.5 (R − L) / (2C − L − R). We use zero adjustment at a boundary, for nonpositive curvature in this expression or when a neighbor is higher. The clocks and acquisition windows are unchanged.

Each scene has 30 pulses at independently jittered spacings of 187.5 to 250 ms. The native X and Y times differ by 4 ms. Exactly 15 ordinals move in each direction, randomly permuted. Short uses the earlier 129-sample taper with carriers at 2700 and 6800 Hz. Long uses a 257-sample taper with carriers at 3200 and 6100 Hz and fresh phases. Thus the two families vary in several ways. Their comparison cannot isolate duration alone. Pulse shapes at a given ordinal and the independent sensor backgrounds are held fixed between X and Y. The noise-only control matches ShortX energy per receiver before cropping.

The detector sees one anonymous 459-frame track and its clock. It gets no event marks, count, grouping hypothesis, partner identity or movement labels. H denotes the frozen WhAM block 10 energy projection. A denotes the direct spectral projection. After selecting peaks by the existing mean-plus-one threshold and 50 ms suppression, we keep every peak index and fit a parabola to that frame and its two neighbors. The vertex can move at most half a frame. No latency correction or training was used. Sealed predictions precede access to the source schedules.

There are 24 independent scenes. Each contains two families, two recordings X and Y per family, two receivers and two crops offset by 437.5 ms. Every complete scene therefore provides 16 signal tracks, 8 matched comparisons and 464 successive intervals. The same underlying movement schedule is reused within a scene. Counts of individual events and intervals are descriptive only.

## Registered scene decisions

A complete scene requires exactly 30 coarse detections with all ordinal matches within 35 ms on all 16 signal tracks. Noise clearance requires no detected peaks on all four noise-only views. Both controls require at least 20 successful scenes. Incomplete scenes fail the signal criteria.

For direction, each of eight comparisons must contain at least 15 same-index pairs and recover at least 75% of their signs. Ties count as errors. The sham repeats the rule with signs rotated forward by seven ordinals. Require at least 20 successful direction scenes and at most one sham success.

For interval accuracy, the sum of absolute errors across **all** intervals must drop by at least 10% from a positive baseline and improve strictly within each family. Require 20 successful scenes. A movement can have the right sign and an inaccurate magnitude. These two claims are decided separately.

| Readout | Complete | Noise clear | Direction | Sham | Interval | Direction decision | Interval decision |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| H | 24 | 23 | 24 | 0 | 24 | Pass | Pass |
| A | 0 | 24 | 0 | 0 | 0 | Stop | Stop |

H detected all 30 impulses in all 384 signal tracks within the prescribed tolerance. One spurious peak occurred in one of the 96 noise-only views, leaving 23/24 noise-clear scenes. No view was removed. All 24 H scenes lowered the interval error by 49.91% to 57.09% individually. No scene passed the rotated-sign sham.

**Acoustic comparison limit.** The original spectral readout A detected 30 peaks in all 192 Short tracks, with complete matching. It detected zero peaks in all 192 Long tracks. This failure is visible in the X and Y peak counts of the [paired records](s58-pairs.csv). It cleared noise in all 24 scenes. No A scene met the completeness requirement. Its direction and interval performance on complete scenes is undefined. We did not retune its spectral axis or threshold, substitute a different baseline or remove Long tracks. This test cannot establish an advantage over acoustic methods in general.

## How much of the motion was measurable?

Of 5,760 paired H event observations, 4,312 (74.9%) retained the same coarse index. All 192 family-by-view comparisons contained 17 to 29 such ordinals. The lowest proportion of correct signs in one comparison was 94.4%. A coarse readout alone gives a zero displacement on these observations by construction. Conditional counts cannot serve as population accuracy for anonymous single records.

| Readout | Family | Pool | Same frame | Correct | Reversed | Tied | Correct rate | Sham rate | Mean signed displacement, ms |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| H | Short | 2880 | 2154 | 2154 | 0 | 0 | 100.0% | 48.0% | 2.532 |
| H | Long | 2880 | 2158 | 2151 | 7 | 0 | 99.7% | 48.5% | 2.417 |
| H | Both | 5760 | 4312 | 4305 | 7 | 0 | 99.8% | 48.3% | 2.474 |

Signed displacement multiplies the estimate of Y minus X by the true sign. An exact measurement would give +4 ms. The observed average of **+2.474 ms** on this selected subset recovers only about 62% of that magnitude. The estimates preserve order more reliably than scale. The 99.8% sign result counts dependent observations within 24 independent scenes.

## Absolute interval error on unselected events

| Readout | Family | Intervals | Frame centers, ms | Refined, ms | Reduction, % |
| --- | --- | ---: | ---: | ---: | ---: |
| H | Short | 5568 | 5.975 | 2.632 | 55.95 |
| H | Long | 5568 | 5.998 | 2.840 | 52.65 |
| H | Both | 11136 | 5.986 | 2.736 | 54.30 |

These are mean absolute errors in **successive time differences**, using all 30 events per track. Pooling includes events that changed peak index and does not select for a correct direction. The 54.30% reduction reflects the same untrained interpolation on every track. A constant correction to every timestamp would cancel in this endpoint.

## Limits and integrity

The two matched records share background and pulse identity. Displacements are balanced and isolated. The paired score measures relative movement under these controls. It does not imply general timing accuracy on overlapping sources, other propagation paths or unseen real acoustic conditions. There was no discrete-versus-continuous decision here. A future test must determine whether improved timing survives the original structural controls and a capable direct acoustic baseline. W2 and earlier stops including W v1.0 stand. No field or independent assessment material was used. A closed check through the coordinator remains necessary for field inference.

Four engineering encoder inputs preceded 480 distinct study inputs. No exact native input matched the prior inventory of 23,506. Collection took 348.19 seconds. The projection cross-check differed by at most 8.89e−15. Replay reconstructed all waveform hashes and matched signal controls. Spectral error was at most 1.34e−15. Independent code verified all 960 predictions and 17,281 refined timestamps with no rounding allowance used. A separate integer calculation reproduced all 48 scene-by-method decisions and interval sums.

## Replay

Extract the local archive with file contents intact. Keep assertions enabled. Tested using Python 3.10.10, NumPy 2.2.6, SciPy 1.15.3 and threadpoolctl 3.6.0. These commands verify the saved projections through decision arithmetic and regenerate the synthetic waveforms. Re-encoding requires the pinned local engine, original model weights and prior inventories.

```text
python -I -B s58_predict.py --check
python -I -B s58_verify.py
python -I -B s58_score.py --check
python -I -B s58_count.py
python -I -B s58_replay.py
python -I -B s58_sanity.py
```

| Artifact | SHA-256 |
| --- | --- |
| Input seal | `d72ad5cc83a55ffda060a4f97cf88050de92bee0ae45ef3b1ba19687d131bf1d` |
| Prediction lock | `34683f2c22f28d6acd514f79edf4cc6ca4fe63cbff5f2cede5562eaf4aa9e339` |
| Decision ledger | `e5d29ceafca56c3e328131a5036552115f7043c169c3d62f06bfa7833199d142` |
