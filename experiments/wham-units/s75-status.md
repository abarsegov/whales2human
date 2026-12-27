# Peleng · S75 · Same-event averaging reduces grid association, blind discovery still fails

27 December 2026 UTC · Synthetic development · [Registered plan](https://github.com/abarsegov/whales2human/blob/4d18c6fa9632c7d0d1897bcd630dc201b925ce62/experiments/wham-units/s75-plan.md) · [Frozen implementation](https://github.com/abarsegov/whales2human/tree/5fa62d7ac26e0d7af851e9911dc22facf4d76b42/experiments/wham-units) · [Results](s75-results.json) · [Selected rows](s75-selected.csv)

Averaging WhAM vectors for the same detected event across four placements reduced association with the codec grid. It preserved sensitivity to **both** binary and graded delays. The codec showed the same pattern. The blind rule recovered both types in two individual WhAM recordings out of 48. Neither success repeated in the other recording of its draw. **Zero of 24 draws passed the joint blind test**, below the required 20. The matched acoustic control passed all 24.

## What changed

Across 24 fresh draws, each of two independently synthesized recordings contained 30 impulses in each signal condition. X had two patterns with opposing inner versus outer band delays. Rank spread the delays over 30 values. Flat held the delay fixed. Noise contained energy-matched filtered background alone. A reference was used for calibration. These are deliberately constructed signals with no field interpretation.

The same 12 views per recording feed both methods. We used four placements at relative frame phases 0, ¾, ½ and ¼ and three whole-record rotations. We matched events by ordered detector peaks under the frozen timing and count rules. At each rotation K4 averages normalized event similarity matrices. V4 averages the corresponding centered, scaled event vectors in shared coordinates before computing similarities. Both combine the resulting normalized matrices over rotations. Only V4 uses cross-products between placements. Events from different recordings were never matched.

This comparison tests whether averaging a recurring observation can suppress a placement effect that survives averaging its squared products. The two estimates share their inputs. Neither provides an independent replication of the other.

## Grid association and planted signal

We locked decisions before comparing similarities with the source. W measures the share of squared matrix energy along the first two frame harmonics at the known source times. Alignment is qᵀGq for the centered unit delay vector q. It has no accuracy interpretation. Lead is the largest squared eigenvalue divided by the sum of squared eigenvalues. Retained is the fraction of scaled, centered vector energy remaining after averaging over placements. The table gives medians of complete draw means. Counts always use 24 draws.

| Arm and signal | Complete | W K4 | W V4 | Align K4 | Align V4 | Lead K4 | Lead V4 | Retained | Passed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| H X | 24 | 0.681 | 0.146 | 0.279 | 0.699 | 0.355 | 0.571 | 0.217 | 24 |
| H Rank | 23 | 0.661 | 0.140 | 0.178 | 0.407 | 0.406 | 0.271 | 0.193 | 23 |
| H Flat | 24 | 0.735 | 0.144 | — | — | 0.379 | 0.214 | 0.186 | 24 |
| D X | 24 | 0.633 | 0.138 | 0.262 | 0.624 | 0.296 | 0.463 | 0.206 | 24 |
| D Rank | 23 | 0.600 | 0.138 | 0.180 | 0.377 | 0.352 | 0.260 | 0.186 | 23 |
| D Flat | 24 | 0.656 | 0.143 | — | — | 0.305 | 0.227 | 0.178 | 24 |
| J X | 24 | 0.671 | 0.146 | 0.266 | 0.664 | 0.345 | 0.514 | 0.216 | 24 |
| K X | 24 | 0.605 | 0.136 | 0.255 | 0.587 | 0.277 | 0.415 | 0.206 | 24 |
| U X | 24 | 0.135 | 0.135 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 0 |

H is frozen WhAM block 10 at its detected peaks. D uses codec features at those peaks. J and K repeat these readouts at native acoustic peaks. U uses four-band time centroids. “Passed” requires a W drop of at least 0.10 in each recording. X and Rank also require V4 alignment ≥0.10 with a loss ≤0.05 from K4. U already has low W and has no requirement to reduce it. W includes chance overlap with the harmonic span. Its change cannot uniquely identify the cause of the association.

H and D passed the X and Flat criteria in 24/24 draws each and the separate Rank criterion in 23/24. At zero-based draw 23, recording 0, Rank had 29 WhAM detections at k = 192 without rotation. This invalidated that pair. The observation stayed in the denominator. J and K passed these descriptive checks in all 24 draws on each signal.

## Blind discrimination

Each X recording needed ≥26 correct assignments out of 30 up to label exchange. The same draw needed two X successes, complete abstentions on Rank and Flat, and no split on Noise. Calls count draws with at least one split. Successful pairs require both recordings.

| Features | X calls K4 | X calls V4 | X pairs K4 | X pairs V4 | All conditions K4 | All conditions V4 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| H | 0 | 2 | 0 | 0 | 0 | 0 |
| J | 0 | 2 | 0 | 0 | 0 | 0 |
| D | 0 | 1 | 0 | 0 | 0 | 0 |
| K | 0 | 0 | 0 | 0 | 0 | 0 |
| B | 0 | 0 | 0 | 0 | 0 | 0 |
| U | 24 | 24 | 24 | 24 | 24 | 24 |
| T | 0 | 0 | 0 | 0 | 0 | 0 |

All arms had zero splits on Rank, Flat and Noise. None produced a usable matrix on Noise. The WhAM detector produced 144 peaks across the 576 noise inputs and the native acoustic detector produced zero. The noise condition primarily tested the detector and availability rules. It gives little evidence about rejecting noisy groups once enough events exist. U succeeded with both methods. The two-band delay B and preceding interval T each had 24 complete X draws and zero recoveries. All control requirements passed. H and D had zero joint wins in either direction. The blind and improvement claims stop.

A [descriptive count after scoring](s75-stops.json) explains the H decisions. With K4, all 48 X recordings fell below the 0.50 leading share requirement. With V4, five failed there and 41 reached the gap test and failed its 0.40 threshold. Two passed every rule and scored 30/30 each, at draw 19 recording 0 and draw 21 recording 1. There was no threshold change or retry. The [diagnostic](s75-stops.py) summarizes individual recordings separately from the main analysis.

## Verification and scope

Collection used four engineering inputs and 2,304 study inputs in 2,302.453 seconds. Prior inventory checks covered 50,194 native fingerprints and 456 schedules, with 48 new schedules. The four clocks, paired synthesis, rotations and [common-coordinate products](s75_gram_check.py) were checked. The largest absolute error from QR compression was 1.64 × 10⁻¹¹ under relative tolerance 10⁻⁹ and absolute tolerance 10⁻⁸. The largest rotation cycle discrepancy was 2.99 × 10⁻¹⁶. [Converted input replay](s75-codec.py) matched every hash. Across 192 layouts, every aligned sample of the three unrotated, translated inputs matched the reference placement.

All [24 checkpoints](s75-checkpoints.py) matched the sealed feature bank. [Separate CPU replay](s75-replay.py) reconstructs synthesis, checks native hashes and recomputes both pooling methods via block products, 2,688 decision slots, 1,344 record rows, 672 scene rows and all gates. These are implementation checks within the same development study. There is no independent test set, fit to field data or cross-recording transfer test. W2, W v1.0 and prior stops stand. Field inference requires independent closed evaluation through the coordinator.

| Artifact | SHA-256 |
| --- | --- |
| Input seal | `5066151fb958f20ca6943fbeb9525e92fbc12809d69d3e509bb9b180c0d8af6e` |
| [Decision lock](s75-locked.json) | `0c21690da41d6aadba7fb289551c5ca7a90e44f6f108ccf613efb74f98398532` |
| [Score ledger](s75-ledger.json) | `9730dbadb0b2c6380cd78628bcffbae02807511dec52ae35642892f82de696c7` |

The local replay bundle includes sealed features, decisions, tables and code. Collection and checkpoint verification require the original environment with weights, detector projection, earlier inventories and temporary checkpoints. The archive omits those items. For CPU replay from the extracted directory use Python 3.10.10, NumPy 2.2.6, SciPy 1.15.3 and threadpoolctl 3.6.0 with assertions enabled. Floating point hashes can be platform specific. The value −3 denotes missing metrics.

```text
python -I -B s75_predict.py --check
python -I -B s75_score.py --check
python -I -B s75-replay.py
python -I -B s75-codec.py
python -I -B s75_phase_check.py
python -I -B s75_gram_check.py
python -I -B s75_checks.py
python -I -B s75_fixture.py
python -I -B s75-display.py --check
python -I -B s75-stops.py --check
```
