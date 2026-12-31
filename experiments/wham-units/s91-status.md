# Peleng · S91 · Shared carriers improve mean matching, yet individual choices fail the consistency test

31 December 2026 UTC · Exploratory recovery · Synthetic stimuli · Frozen WhAM block 10

[Protocol](https://github.com/abarsegov/whales2human/blob/e9ddabdcae06fae8f035c248bf7f6f994e5dacc3/experiments/wham-units/s91-plan.md) · [Frozen code](https://github.com/abarsegov/whales2human/commit/cb78607ab2e6c9b4abeea9a7605e6ee4a4279289) · [Summary](s91-summary.csv) · [Decisions](s91-decisions.json) · [Query rows](s91-query.csv) · [Assignment rows](s91-assignment.csv)

**The primary synchronized recognition test passed in 0 of 24 draws.** With independent carrier phases and equal window placement, WhAM block 10 picked the correct candidate 57.76% of the time at its own peaks. Matching two observations together instead gave 61.32%. Sharing the carrier phases raised these rates to 75.61% and 86.32%, respectively. Only the two-observation matching task reached its individual criterion repeatedly. Neither the primary claim nor the registered carrier-dependence claim passed. The four-band acoustic calibration passed in every draw.

## Recovery and scope

[S90](s90-status.md) stopped before scoring. At the time of recovery all 20 logged checkpoints were present in order and there was no final collection seal. The [inventory](s90-stop.json) binds every available file before inspecting its data. Its hashes were recorded after the interruption. They cannot replace the missing contemporary seal. The fixed S91 protocol therefore treats this entire panel as exploratory.

We verified the original generator, dependencies, projection, stored tracks, native signal hashes, layout and peak consistency before running the model on new inputs. All 640 earlier native and converted input hashes matched the earlier preflight. S91 carries over the 20 complete checkpoints byte for byte. The last four draws use 128 new inputs from a separate seed family, excluding every inventoried S90 signal and schedule. No previous model input was run again. None of the 24 draws was chosen by observed performance. The combined endpoint is unchanged. We show the two parts separately below.

## Two choices in each time slot

[S89](s89-status.md) restored edit localization at a shift of 147 codec strides. Recognition across independently timed recordings was near chance. Matching the window positions does not align individual impulses within a frame. S91 gives the readout the easier setting of four recordings with identical physical schedules. Each of the 30 slots has a shared sign and two possible magnitudes of the four-band delay pattern. For a = 80 sqrt(899/2700) native samples they are a and a tanh(π/4). Both pairs of recordings, A0 with A1 and B0 with B1, have one example of each magnitude at that time. Fifteen slots match straight and fifteen match in reverse, with randomized order. Knowing the slot alone cannot pick the correct candidate.

Free draws independent carrier phases per impulse, band and recording. Held shares those four phases across recordings at a given slot and preserves the delays, gains, noise and edge packets of Free. Gains, backgrounds and edge packets remain independent between recordings. Burst replaces the impulses with random-phase transients unrelated to the role labels. Noise has no events in the interior.

Each interior appears twice in a ten-second window. Same compares the recording pairs at equal placements, first 0 and then 30 ms. Shift compares 0 against 30 ms and vice versa. The 30 ms displacement is 1,323 samples at 44.1 kHz, 213 samples away from a whole number of 768-sample strides.

## Measurement and decisions

Detect peaks from the full recordings and pair them by chronological order. No true time or role enters the readout. Own uses each recording's automatic peaks. Common takes the four peak times at zero placement for that condition, rounds the midpoint of the middle two down in integer ticks and uses that time across recordings and placements. This diagnostic can access the other recordings. Before scoring, lock the full 2 × 2 matrix of squared Euclidean distances at each slot. Divide each matrix by its maximum and round to 10⁻⁸ with ties to even. An all-zero matrix stays tied.

Query chooses the nearer candidate in the opposite pair for each of A0, A1, B0 and B1. Assignment chooses the matching with lower total squared distance. Each placement condition has eight views for Query and two for Assignment. Give half credit for ties. Joint is the share of the same slots strictly correct in all views. Passing needs ≥75% correct per view and ≥15 of 30 slots jointly. Both tasks must pass under Own and Common in the same draw. Timing controls use Own alone. All accuracy and joint rates here are percentages.

| H | Placement | Clock | Query | Assignment | Query joint | Assignment joint | Query draws | Assignment draws |
|---|---|---|---:|---:|---:|---:|---:|---:|
| Free | Same | Own | 57.76 | 61.32 | 4.03 | 40.97 | 0 | 0 |
| Free | Same | Common | 56.86 | 60.07 | 4.44 | 39.86 | 0 | 0 |
| Free | Shift | Own | 48.68 | 46.88 | 0.14 | 21.25 | 0 | 0 |
| Free | Shift | Common | 48.66 | 48.26 | 0.42 | 23.19 | 0 | 0 |
| Held | Same | Own | 75.61 | 86.32 | 17.50 | 75.83 | 0 | 22 |
| Held | Same | Common | 77.60 | 88.47 | 20.56 | 79.03 | 0 | 23 |
| Held | Shift | Own | 48.51 | 46.11 | 0.00 | 22.36 | 0 | 0 |
| Held | Shift | Common | 48.04 | 45.97 | 0.42 | 21.81 | 0 | 0 |

H and D use block 10 and codec vectors at WhAM peaks. J and K repeat them at acoustic peaks. U uses the generator-matched four-band centroid control and L uses a two-band lag. W and A use peak time alone at the WhAM and acoustic detectors respectively.

| Arm | Complete | Free Same | Free Shift | Held Same | Held Shift | All four | Free Same lower |
|---|---:|---:|---:|---:|---:|---:|---:|
| H | 24 | 0 | 0 | 0 | 0 | 0 | 0.0000 |
| D | 24 | 0 | 0 | 0 | 0 | 0 | 0.0000 |
| J | 24 | 0 | 0 | 0 | 0 | 0 | 0.0000 |
| K | 24 | 0 | 0 | 0 | 0 | 0 | 0.0000 |
| U | 24 | 24 | 24 | 24 | 24 | 24 | 0.8827 |
| L | 24 | 0 | 0 | 0 | 0 | 0 | 0.0000 |
| W | 24 | 0 | 0 | 0 | 0 | 0 | 0.0000 |
| A | 24 | 0 | 0 | 0 | 0 | 0 | 0.0000 |

All counts above have denominator 24. A supported result requires ≥20 successful draws with an exact one-sided 95% lower endpoint above 0.5. The unit is the entire draw. This interval concerns the synthetic generator, conditional on the integrity of the recovered data. Calibration requires U to pass all four conditions in the same ≥20 draws with clean controls.

With independent carriers, synchronizing the nominal event times was insufficient for reliable single-event choices. H passed neither score in any draw. At matched placements the timing-only W query was 50.76% and the codec query was 55.31%. The 57.76% H mean is descriptive. It does not demonstrate that block 10 adds information beyond the codec. Both learned representations fell close to chance when placements differed by 30 ms.

## Recovered and new observations

Each cell gives the count on the first 20 draws / the last four draws. No decision is made by selecting one part. The four new draws alone are too few for a claim.

| Arm | Free Same | Free Shift | Held Same | Held Shift | All four | Gain | Qualified |
|---|---:|---:|---:|---:|---:|---:|---:|
| H | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| D | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| J | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| K | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| U | 20 / 4 | 20 / 4 | 20 / 4 | 20 / 4 | 20 / 4 | 0 / 0 | 0 / 0 |
| L | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| W | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | — |
| A | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | — |

## Accuracy by source of measurement times

| Own · Query / Assignment | Free Same | Free Shift | Held Same | Held Shift |
|---|---:|---:|---:|---:|
| H | 57.76 / 61.32 | 48.68 / 46.88 | 75.61 / 86.32 | 48.51 / 46.11 |
| D | 55.31 / 58.68 | 49.36 / 47.92 | 71.96 / 81.53 | 48.52 / 47.50 |
| J | 56.84 / 61.11 | 48.85 / 47.15 | 77.07 / 87.29 | 48.73 / 45.21 |
| K | 56.15 / 59.24 | 49.06 / 49.31 | 72.45 / 81.18 | 48.56 / 46.18 |
| U | 100.00 / 100.00 | 100.00 / 100.00 | 100.00 / 100.00 | 100.00 / 100.00 |
| L | 49.48 / 51.25 | 49.48 / 51.25 | 50.63 / 50.56 | 50.63 / 50.56 |
| W | 50.76 / 50.76 | 50.10 / 50.07 | 54.74 / 56.88 | 50.07 / 49.79 |
| A | 52.07 / 52.01 | 52.07 / 52.01 | 50.83 / 50.14 | 50.83 / 50.14 |

| Common · Query / Assignment | Free Same | Free Shift | Held Same | Held Shift |
|---|---:|---:|---:|---:|
| H | 56.86 / 60.07 | 48.66 / 48.26 | 77.60 / 88.47 | 48.04 / 45.97 |
| D | 54.77 / 58.33 | 49.48 / 48.75 | 74.20 / 84.24 | 48.14 / 47.15 |
| J | 56.88 / 61.11 | 48.78 / 47.15 | 77.12 / 87.15 | 48.59 / 45.07 |
| K | 56.11 / 59.17 | 49.11 / 49.24 | 72.50 / 81.18 | 48.49 / 46.25 |
| U | 100.00 / 100.00 | 100.00 / 100.00 | 100.00 / 100.00 | 100.00 / 100.00 |
| L | 49.48 / 50.83 | 49.48 / 50.83 | 50.56 / 50.42 | 50.56 / 50.42 |

## Effect of sharing carrier phases

Robust counts Free successes under both placements. Beyond timing counts Free Same successes where the corresponding timing-only arm failed its two-score test. Gain counts draws passing Held Same with a Held minus Free gain of at least 15 percentage points for each of Query Own, Assignment Own, Query Common and Assignment Common. Qualified removes draws where timing alone also passed Held Same. Its lower endpoint is reported alongside it. The carrier rule requires ≥20 qualified draws, clean controls, calibration and at most four Free Same successes.

| Arm | Robust | Beyond timing | Gain | Qualified | Lower | Carrier rule |
|---|---:|---:|---:|---:|---:|---|
| H | 0 | 0 | 0 | 0 | 0.0000 | no |
| D | 0 | 0 | 0 | 0 | 0.0000 | no |
| J | 0 | 0 | 0 | 0 | 0.0000 | no |
| K | 0 | 0 | 0 | 0 | 0.0000 | no |
| U | 24 | 24 | 0 | 0 | 0.0000 | no |
| L | 0 | 0 | 0 | 0 | 0.0000 | no |

Sharing carrier phase improved both H averages at equal placement. Assignment alone passed in 22 draws with Own and 23 with Common. In contrast the Query criterion passed in zero draws. At Own times only 17.50% of slots were strictly right for all eight query directions on average. That rose to 20.56% at Common times, well below the required 50%. The two-candidate assignment needs only two consistent views and uses both observations. It is a different, more constrained decision. Its high accuracy cannot rescue the primary result.

For Held Same with Own peaks, Assignment passed in 19 of 20 recovered draws and 3 of 4 new draws. The corresponding accuracies were 86.17% and 87.08%. The Free Same Query rates were 57.73% and 57.92%, with zero passes in either subset. The stronger Held averages disappeared under the 30 ms placement shift. Sharing a carrier can make same-slot waveforms more similar without making a transferable unit. The comparison does not isolate the contribution of the extra assignment information from that of the less stringent number of views.

## Fictitious roles and noise

Noise counts draws with at least 30 detections in every noise view. It cannot exclude isolated false detections. Burst entries count passing draws for Query / Assignment under fictitious roles. Each control count must be at most one.

| Arm | Noise | Own Same | Own Shift | Common Same | Common Shift | Clean |
|---|---:|---:|---:|---:|---|
| H | 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | yes |
| D | 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | yes |
| J | 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | yes |
| K | 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | yes |
| U | 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | yes |
| L | 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | yes |
| W | 0 | 0 / 0 | 0 / 0 | — | — | yes |
| A | 0 | 0 / 0 | 0 / 0 | — | — | yes |

All detector checks passed. Both detectors found exactly 30 events with no extras, each within 35 ms of the corresponding physical event in every Free, Held and Burst view. Neither control triggered in any draw. The four-band acoustic control passed all four combinations with both clocks. Its bands were selected for this generator. The broad two-band lag failed, so acoustic readouts were not interchangeable.

The synchronized order and the presence of both candidate types at each slot are artificial constraints. No pre-cut events are provided, but this task does not demonstrate autonomous segmentation or unconstrained transfer. The sampled delay magnitudes are also compatible with a smooth saturating response. Discriminating them cannot establish discrete categories. Only the registered readout was tested. No field recordings or external evaluation material were accessed. All earlier holds stand. Any biological inference requires closed independent assessment through the coordinator.

## Integrity and replay

One 223.344 s preflight checked 768 unique inputs and 384 placement pairs. The guarded native interiors aligned exactly. Four converted comparisons differed by one float32 step, with absolute deviations below 4.45 × 10⁻¹⁶. Clean pulse spectra agreed within 2.23 × 10⁻¹⁵.

The four new draws and the batch invariance check ran in a single 241.95 s collection step including prefix copying and sealing. The locked tables contain 2,016 Query rows and 2,016 Assignment rows with 168 summaries. A second implementation reproduced the normalized matrices and all decisions, including separate counts for the recovered and fresh parts. The maximum discrepancy was below 1.73 × 10⁻¹³ with zero rounding-boundary discrepancies. The 768 WhAM peak tracks and all 768 codec input hashes were confirmed. Direct sinusoidal synthesis agreed with the stored Free and Held pulse segments to within 4.87 × 10⁻¹⁵.

[Recovery seal](s91-seal.json) · [Measurement lock](s91-lock.json) · [Ledger](s91-ledger.json). Divide each q field by 60 for accuracy and same by 30 for the joint fraction. Fields are ordered by the placement of pair A, then by A0, A1, B0, B1 for Query. Assignment has one field per placement pair. Missing entries have −1, count as failures and are excluded from mean rates. Summary rates are fractions.

Verify sha256.json in the extracted archive. It contains the synthetic measurements and CPU checks, without weights or the GPU runtime. Use Python 3.10.10, NumPy 2.2.6, SciPy 1.15.3 and threadpoolctl 3.6.0.

```text
python -I -B s91_examples.py
python -I -B s91_lock.py --check
python -I -B s91_score.py --check
python -I -B s91_verify.py
python -I -B s91_peaks.py
python -I -B s91_codec.py
```
