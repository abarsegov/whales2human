# Peleng · S88 · The response survives fixed measurement times but fails across window placements

29 December 2026 UTC · Fresh synthetic test · Frozen WhAM block 10

[Plan](https://github.com/abarsegov/whales2human/blob/c04b7f1ca12d00dbadb5e6516e34858340dc1217/experiments/wham-units/s88-plan.md) · [Implementation frozen before signal generation](https://github.com/abarsegov/whales2human/commit/28d1600aafbdc2994c7fd1fa82d0c37c9d58dd8f) · [Summary by view](s88-summary.csv) · [Decisions](s88-decisions.json)

**The primary fixed-time test passed in 24 of 24 draws.** When both versions were read at the times detected in the original recording, modified events ranked higher in 99.89% of comparisons by distance changes and 99.99% by direct vector changes. The same 24 draws passed for the codec. Moving only the measurement times on an unchanged recording also localized the edits. Changing the relative position of the two versions in the ten-second window broke localization even at agreed times. Centrality in a single recording failed.

## What the fresh experiment isolates

[S87](https://github.com/abarsegov/whales2human/blob/027fa92ece02e2da59c899365af42c8a227cb035/experiments/wham-units/s87-status.md) left a timing confound. Peaks move when a signal changes. A vector extracted around the new peak may therefore differ even when the underlying frame sequence stays fixed. S88 stores full frame sequences from a new seed family so that both versions can be read at precisely the same automatically detected times. No simulator boundary or role enters peak detection, pooling or score construction. True times are used only for evaluation and coverage checks after locking the arrays.

The original version B contains two signed levels. In version P the four-band delays move inward on 14 of 30 events. Sixteen anchors keep their original physical pulses. Times, phase, recording gain and noise match across these versions. Two contexts per draw vary those nuisances independently and reorder the identities. The two placements per context differ by 1.92 seconds, a quarter stride modulo the codec clock. True correspondence is used for joint evaluation across contexts only.

Write Pp for the representation of P measured at automatic peaks of P. Pb reads P at the peaks of B. Bp and Bb read the same B frames at the two sets of peaks. The fixed-time comparisons Pb versus Bb and Pp versus Bp remove movement of the measurement center from the comparison. Bp versus Bb and Pp versus Pb hold the frame sequence fixed and relocate the readout. Timing-only tests receive centers from the other version and therefore require the paired intervention.

## Two distinct ways to find an edited event

Rel uses the median absolute change in the 29 Euclidean distances from an event to its peers. Direct measures the norm of its own vector change in a common coordinate system. The latter guards against incident edges changing solely because of edits to other events. The model still has context and even physically unchanged anchors can respond.

Each of 14 edits is compared with eight anchors of its sign. The 112 dependent comparisons per view give AUC with half credit for ties. Joint is the fraction of the same identity comparisons won strictly in all four views. Each score needs at least 75% AUC in every view and 50% joint. Both must pass on the same ≥20 of 24 draws, with clean controls and an exact one-sided 95% lower confidence bound above 0.5. The lower bound for 24 of 24 is 0.8827. It describes this synthetic generator only.

The table reports percentage rates averaged over the views or draws of H. R, D and Both count successful draws by the relational score, the direct score and their intersection.

| H comparison | Rel AUC | Direct AUC | Rel joint | Direct joint | R | D | Both |
|---|---:|---:|---:|---:|---:|---:|---:|
| Total | 99.91 | 99.99 | 99.63 | 99.96 | 24 | 24 | 24 |
| FixedB | 99.89 | 99.99 | 99.55 | 99.96 | 24 | 24 | 24 |
| FixedP | 99.90 | 100.00 | 99.55 | 100.00 | 24 | 24 | 24 |
| TimeB | 95.96 | 97.10 | 84.86 | 88.95 | 24 | 24 | 24 |
| TimeP | 95.73 | 97.14 | 83.85 | 89.10 | 24 | 24 | 24 |
| Cross | 52.98 | 52.05 | 14.32 | 14.96 | 0 | 0 | 0 |
| CrossFixed | 52.70 | 50.88 | 8.44 | 13.32 | 0 | 0 | 0 |
| NullTotal | 48.88 | 48.51 | 5.17 | 5.99 | 0 | 0 | 0 |
| NullFixed | 49.28 | 48.30 | 5.84 | 5.88 | 0 | 0 | 0 |
| NullTime | 49.60 | 49.93 | 6.70 | 7.55 | 0 | 0 | 0 |

Total changes waveform and times together. FixedB takes both sets of features at b, FixedP at p. TimeB and TimeP move the readout on unchanged B and P frames respectively. Cross uses each version's own centers at opposite placements. CrossFixed uses the same times from B for both versions across placements. It gave 52.70% and 50.88% AUC. Fixing the readout times therefore does not rescue transfer across this change of placement. Window context and codec phase changed together.

## Replication and controls

H and D use the WhAM detector for frozen block 10 and codec features. J and K use the same features at native acoustic peaks. U uses energy centroids in four bands matched to the simulator. L uses a broad two-band lag. The paired columns require both scores. Donors is the intersection of FixedB and FixedP successes. Robust is the intersection of FixedB and CrossFixed successes. Single uses a distinct centrality score in P alone. All counts have denominator 24.

| Arm | Complete | Total | FixedB | FixedP | Donors | TimeB | TimeP | Cross | CrossFixed | Robust | Single |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| H | 24 | 24 | 24 | 24 | 24 | 24 | 24 | 0 | 0 | 0 | 0 |
| D | 24 | 24 | 24 | 24 | 24 | 24 | 23 | 0 | 0 | 0 | 0 |
| J | 24 | 24 | 24 | 24 | 24 | 1 | 1 | 0 | 0 | 0 | 0 |
| K | 24 | 24 | 24 | 24 | 24 | 1 | 1 | 0 | 0 | 0 | 0 |
| U | 24 | 24 | 24 | 24 | 24 | 1 | 1 | 24 | 24 | 24 | 24 |
| L | 24 | 24 | 24 | 24 | 24 | 1 | 1 | 24 | 24 | 24 | 0 |

Calibration passed. The independent acoustic detector preserved the fixed-time result for the learned features, while the timing-only tests at those peaks passed on just one draw. Absolute movement of WhAM peaks alone gave 96.95% AUC and 24 successful draws. Absolute movement of acoustic peaks gave 65.18% and one successful draw. The timing cue depends on the detector. Its presence is compatible with a strong waveform effect.

## How large were the effects?

Before taking norms, define F as the waveform contrast averaged over both sets of centers and T as the timing contrast averaged over the two waveforms. I is their interaction. The measured change Pp − Bb equals F + T. Its squared norm includes the cross term 2⟨F,T⟩. The analysis checks both identities. The [plan](s88-plan.md) specifies all equations.

[Components](s88-components.csv) are computed within view separately for edited events and anchors. F and T below are medians of root mean square norms. Their scales differ between arms. On edits let E = Σ‖F‖² + Σ‖T‖². Ratio is the median Σ‖F‖²/E in percent, Int is median √(Σ‖I‖²/E), and Dot is median 2Σ⟨F,T⟩/E. Min is the median of each draw's worst ratio in percent. Last is the number of draws with ratio ≥75% in all four views.

| Arm | Edit F | Edit T | Anchor F | Anchor T | Ratio | Int | Dot | Min | Last |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| H | 50.58 | 6.049 | 2.829 | 0.1933 | 98.58 | 0.06356 | -0.01131 | 97.33 | 24 |
| D | 8.582 | 0.8759 | 0.000 | 0.02802 | 98.92 | 0.06482 | -0.007205 | 98.14 | 24 |
| J | 52.67 | 0.3290 | 2.851 | 0.000 | 100.00 | 0.003287 | -0.00001363 | 99.99 | 24 |
| K | 8.881 | 0.04850 | 0.000 | 0.000 | 100.00 | 0.003299 | -0.00001977 | 100.00 | 24 |
| U | 31.16 | 0.01607 | 0.000 | 0.000 | 100.00 | 0.00001332 | 1.193e-8 | 100.00 | 24 |
| L | 0.6065 | 0.01186 | 0.000 | 0.000 | 99.96 | 0.0002002 | 0.0009405 | 99.92 | 24 |

On edited events the median H waveform norm was about 8.36 times the median timing norm. Even a smaller timing response can distinguish edits when its value on anchors is much smaller still. The energy ratio is not the percentage of correct answers caused by the waveform, or an estimate of biological importance. Both effects rely on a paired reference.

## Fictitious roles and coverage

NullTotal, NullFixed and NullTime replace P with independent random-phase transients S. Nominal roles are then fictitious. Paired control entries count passing draws separately for Rel / Direct. OneBinary and OneBurst use centrality in the two control conditions. Noise counts draws with at least 30 detections in every view. A zero here does not exclude isolated false detections. All draws had 30 automatic detections with no extras within 35 ms throughout the signal conditions.

| Arm | Noise | NullTotal | NullFixed | NullTime | OneBinary | OneBurst | Single AUC % |
|---|---:|---:|---:|---:|---:|---:|---:|
| H | 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 | 0 | 48.87 |
| D | 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 | 0 | 48.47 |
| J | 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 | 0 | 48.63 |
| K | 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 | 0 | 48.62 |
| U | 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 | 0 | 100.00 |
| L | 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 | 0 | 55.52 |

## Verification and stop

The 63.859 s preflight checked 384 unique inputs and 192 alignments. It excluded 85,501 earlier native hashes, 14,211 converted inputs and 842 schedules. Two sample differences after conversion were one float32 step each. Native guarded blocks aligned exactly. The single 385.16 s GPU collection retained 24 checkpoints, with the original clock, unmodified frozen weights and 100 active adapters. Draw 24 was engineering only. Neither S81 nor S86 was rerun.

The [collection seal](s88-seal.json), [score lock](s88-lock.json) and [ledger](s88-ledger.json) bind the measurements. CPU checks reproduced the 384 codec input tensors, recovered all 384 WhAM peak sequences with rational offsets, and verified the acoustic peaks, alternate extraction, vector contrasts and all decisions. Independent dimensionless scores differed by at most 3.59 × 10⁻¹⁴, with zero rounding-boundary cases. The [draw table](s88-draws.csv) has 3,360 rows. Divide q0 through q3 by 224 for AUC, ordered by placement then context. Divide same by 112 for the joint fraction. Summary rates are fractions.

Verify sha256.json in the extracted local archive. Use Python 3.10.10, NumPy 2.2.6, SciPy 1.15.3 and threadpoolctl 3.6.0. The archive contains synthetic measurements and CPU checks. It omits weights and the GPU runtime. No second forward pass is needed.

```text
python -I -B s88_examples.py
python -I -B s88_lock.py --check
python -I -B s88_score.py --check
python -I -B s88_verify.py
python -I -B s88_peaks.py
python -I -B s88_codec.py
```

This resolves one ambiguity of the matched S87 response. It does not establish intrinsic units, stable order, placement invariance or unpaired discovery. S86 and earlier failures stand. No field or external assessment material was used. Any biological inference remains subject to independent closed evaluation through the coordinator.
