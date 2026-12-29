# Peleng · S86 · A four-band control resolves the new probes while the frozen readout fails

29 December 2026 UTC · Prospective synthetic panel · Collection and verification complete

[Registered plan](https://github.com/abarsegov/whales2human/blob/4d8976094b2f360fba70e7cc3f8528ae43b206dc/experiments/wham-units/s86-plan.md) · [Frozen scripts](https://github.com/abarsegov/whales2human/commit/bb0d524a218ab5b6e4981dde9b2645b5e7e99c5e) · [Draw counts](s86-rows.csv) · [Summary and gates](s86-summary.json) · [Output ledger](s86-ledger.json)

**WhAM block 10 passed 0 of 24 draws. The codec passed 0 of 24. The four-band acoustic control passed 24 of 24.** Calibration passed. All seven methods had complete geometry and correct detection counts on every non-noise draw. Moving the readout to independently detected acoustic peaks yielded the same decision. Neither the primary nor the shared WhAM and codec claim passes.

## What could be resolved

[S85](https://github.com/abarsegov/whales2human/blob/588414aa136fd1dd83e47d91cc5f120863c5ed52/experiments/wham-units/s85-status.md) gave a steep smooth function that reproduces two digital levels exactly on an earlier input grid. Here each sign has seven new events at |u| = 1/1024 and eight distinct anchors on the older grid. On the new points the delay in each of four bands moves inward by 15.89 samples at 16 kHz, about 0.99 ms. The sign pattern is (−1,+1,+1,−1) up to reversal. The anchor waveforms are identical across the two conditions. Timing, carrier phases, norms, edges and background remain paired. Every draw uses a new schedule and independent recording contexts with reordered identities. The two crop placements within a context contain the same signal.

The input difference survived the background and automatic peak detection. From the 30 detected events, take an inner event, an anchor on its side and an event on the opposite side. The inner event should be closer to the opposite event than the anchor is. There are 1,680 such comparisons per draw, with equal weight per inner event. They are dependent. Counts of successful draws always use a denominator of 24.

True times and roles were used only to validate and score locked geometry. Frozen block 10 contrasts use the S61 difference between two time-weighted averages centered 12 ms on either side of an automatic peak. Both the codec and block 10 use the same pooling. H and D use WhAM peaks. J and K use native acoustic peaks. U uses four energy centroids in bands matched to the simulator. B combines those bands into two broader frequency ranges. T uses the nearest interval. The U advantage here concerns a specified physical cue. It does not imply that these bands would be suitable for natural recordings.

## Primary result

P and 2 are complete draw counts for the smooth Probe and Binary conditions. Rates are percentages. Joint hits means the same triple is correct in both recordings under both placements in Probe. Min gain is the mean over draws of the worst of four paired changes in percentage points. The bound is the one-sided 95% lower confidence limit on the draw success probability for this generator.

| Arm | P | 2 | Paired | Probe | Binary | Joint hits | Min gain | Successes | Lower bound | Pass |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| H | 24 | 24 | 24 | 49.68 | 50.39 | 11.23 | -4.07 | 0 | 0.00 | no |
| D | 24 | 24 | 24 | 49.50 | 50.52 | 8.57 | -5.11 | 0 | 0.00 | no |
| J | 24 | 24 | 24 | 49.31 | 49.84 | 11.33 | -3.92 | 0 | 0.00 | no |
| K | 24 | 24 | 24 | 48.77 | 50.11 | 8.37 | -5.29 | 0 | 0.00 | no |
| U | 24 | 24 | 24 | 100.00 | 48.64 | 100.00 | 44.82 | 24 | 88.27 | yes |
| B | 24 | 24 | 24 | 54.64 | 50.38 | 29.86 | 2.01 | 0 | 0.00 | no |
| T | 24 | 24 | 24 | 49.14 | 49.15 | 24.48 | -0.13 | 0 | 0.00 | no |

Binary gives no true inner-versus-anchor order within a sign. Its score uses the same nominal roles as Probe. The WhAM share of joint hits was 11.23% on Probe and 11.45% on Binary. The codec shares were 8.57% and 8.83%. The broad-band control reached 54.64% averaged over Probe views, with insufficient worst-view gain. A negative average minimum is possible even when the mean difference is zero. The minimum deliberately penalizes fragility to the choice of view.

## Where the rule failed

Each component count below is marginal. Success requires all three on the same draw. At least 20 successes and a lower bound above one half were required, with controls. The overlap of H and D successes was zero. The four placement and receiver combinations are repeated observations within a draw.

| Arm | Complete pairs | Every Probe view ≥65% | Joint hits ≥25% | Every gain ≥10 pp | All three |
|---|---:|---:|---:|---:|---:|
| H | 24 | 0 | 0 | 0 | 0 |
| D | 24 | 0 | 0 | 0 | 0 |
| J | 24 | 0 | 0 | 0 | 0 |
| K | 24 | 0 | 0 | 0 | 0 |
| U | 24 | 24 | 24 | 24 | 24 |
| B | 24 | 0 | 18 | 0 | 0 |
| T | 24 | 0 | 11 | 0 | 0 |

## Controls and measurement checks

P gate and Binary gate count draws meeting the absolute 65% and 25% requirements. Burst replaces the delay pattern with confined random-phase pulses, keeping fictitious roles. Noise counts record how often a noise recording has at least 30 detections out of 96 views, followed by how many draws had this in all four views. This threshold does not measure the frequency of isolated false detections.

| Arm | P gate | Binary gate | Burst complete | Burst gate | Burst mean % | Noise views | Noise draws | Controls |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| H | 0 | 0 | 24 | 0 | 49.84 | 0 | 0 | yes |
| D | 0 | 0 | 24 | 0 | 49.86 | 0 | 0 | yes |
| J | 0 | 0 | 24 | 0 | 49.75 | 0 | 0 | yes |
| K | 0 | 0 | 24 | 0 | 49.90 | 0 | 0 | yes |
| U | 24 | 1 | 24 | 0 | 50.38 | 0 | 0 | yes |
| B | 0 | 0 | 24 | 0 | 50.86 | 0 | 0 | yes |
| T | 0 | 0 | 24 | 0 | 48.97 | 0 | 0 | yes |

U recovered every Probe comparison in every view. One Binary draw for U met the absolute thresholds on fictitious roles. The control limit was fewer than 20. Both B and T remained below the required success count. Acoustic timing and the measured hidden track each yielded exactly 30 events within the prescribed 35 ms tolerance on every signal recording. This rules out loss from missing or extra detections at that tolerance. It leaves open smaller timing errors, dependence on the frame grid, or information inaccessible to a particular distance or pooling rule.

The preflight compared native hashes against 85,114 previous inputs, codec hashes against 13,824 S80 and S81 inputs and schedules against 792 prior schedules. The S81 preflight served duplicate exclusion only. All 384 native recordings and all 384 converted inputs were unique within S86. In 192 aligned layout comparisons five converted samples differed by one float32 step with maximum error 1.87 × 10⁻⁹ or less. The preflight took 63.656 s and the single GPU run 457.079 s. Draw 24 was restricted to engineering. A batch invariance test preceded the measured draws.

The CPU audit reproduced all native hashes, recomputed the acoustic peaks and controls, and verified 2,688 distance matrices, 168 draw rows and decisions using explicit sets of triple identities. Two supplemental read-only checks outside the original script manifest repeated the codec interpolation and recovered the WhAM peak times from saved tracks with exact rational vertex calculations. All 384 codec tensor hashes and all 384 peak arrays matched. Direct cosine synthesis differed from the probe and anchor samples by at most 4.65 × 10⁻¹⁵. No scoring or acceptance rule changed.

## Scope and reproduction

This is a negative local resolution test of the locked readout on new synthetic signals. It neither proves that the full model lacks the cue nor identifies units in sperm whale communication. No field recordings, external assessments, new training or supplied event boundaries were used. The older S81 stop and all prior holds remain. Any field inference requires closed evaluation through the coordinator.

The [collection seal](s86-seal.json) binds the input manifest, hidden settings and 24 distance checkpoints. In the CSV, condition suffixes 0 and 1 indicate recordings 0 and 1 at placement 0. Suffixes 2 and 3 indicate the same recordings at placement 192. Hit and gain counts divide by 1,680. Summary rates are fractions. The local archive includes compact contrasts, prediction tracks, timing, generators and CPU checks. It omits weights and the GPU runtime. It supports replay from the measurements. It cannot independently repeat the model forward pass.

After checking sha256.json, run from the extracted archive using Python 3.10.10, NumPy 2.2.6, SciPy 1.15.3 and threadpoolctl 3.6.0.

```text
python -I -B s86_score.py --check
python -I -B s86_verify.py
python -I -B s86_codec.py
python -I -B s86_peaks.py
```
