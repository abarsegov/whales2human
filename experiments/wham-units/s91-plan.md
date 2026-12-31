# Peleng · S91 · Synchronized recognition after an interrupted collection

31 December 2026 UTC · Recovery protocol before assessment

[S90 stop and inventory](https://github.com/abarsegov/whales2human/blob/be1ba5698b979c3a0d0348a675eb7ed5723e8297/experiments/wham-units/s90-status.md) · [Original decisions](https://github.com/abarsegov/whales2human/blob/7b6aa67fe58c6acfc8679c822f490696a1af87a2/experiments/wham-units/s90-plan.md)

S90 remains closed without assessment. This separate exploratory recovery retains **every** available checkpoint, zero-based draws 0–19, in order. The original collector did not persist its final seal. The post-interruption hashes were recorded before looking inside the files or scoring. An audit can test internal consistency, but cannot recreate the missing contemporaneous seal. No result here counts as a completed S90 run, a fresh independent replication or field evidence.

## Recovery rules

1. Bind the original preflight, collector start and [inventory](s90-stop.json) in the new preflight. Require exactly 20 original checkpoint files with the recorded digests and sizes. Check all original script and dependency hashes. No post hoc replacement, repair or skipping. Recreate all native and converted inputs of those 20 draws and require equality to their original preflight hashes, exact placement checks and the original indexing. Audit anonymous arrays including raw input, frame dimensions, finite values, projection consistency, track order and numeric clock checks before new inference. Reuse the pinned model and projection. Never run the model on any earlier input.
2. Keep draws 0–19 on [26123090,d,stream]. For draws 20–23 and the technical draw 24 use [26123191,d,stream]. The anonymous indexing permutation alone keeps [26123090,24,91] for all files. Exclude the full S90 input inventory and all 25 S90 schedules for the fresh suffix including technical inputs, together with prior inventories. Reuse none of the four unfinished S90 draws. Do not select by performance, coverage or intermediate measurements.
3. Start one new GPU collection for the four fresh draws and technical checks only. Keep the same two-item batching. Copy the original 20 files byte for byte to separately named S91 files, and check again against their original inventory when sealing, before evaluation and on unpacked replay. Check all 24 draws under the same blind and audit rules. Missing or inconsistent inputs, a failed identity check, or any other breach stops recovery. Preserve S90 files unchanged.
4. Keep the original task, methods, tests and cutoffs exactly. Report counts on all 24 draws, and separately on the reused 20 and fresh four using the same conjunctions, including timing and calibration. The split is descriptive and cannot substitute for the combined rule. The suffix alone is too small for a claim. All confidence bounds describe the generator conditional on the recovered observations being authentic. No setting was chosen using S90 measurements.

## Fixed synthetic task

Use the stream assignment above. Twenty-four synthetic draws. Reserve zero-based draw 24 for engineering only. Four recordings per draw, A0, A1, B0, B1, use one common random 30-event schedule with S89 spacing and guards. Each event has a shared sign and two possible four-band delay magnitudes from S89. With a = 80 sqrt(899/2700) native samples, use inner a tanh(π/4) and outer a. The signed band offsets follow (−1, 1, 1, −1). These values sample a smooth response as well as permitting a two-level description.

At each slot A0 and A1 render complementary magnitudes. B0 and B1 receive a randomized balanced assignment of the same two magnitudes. Within each sign use all four A0,B0 combinations four times except one combination used three times. Omit one congruent combination in one sign and one incongruent in the other. Randomize the sign receiving the congruent omission and the order of all slots. Each draw thus has exactly 15 straight and 15 reversed matches. No model or readout uses slot truth or roles.

Each recording has its own independently drawn gain, noise level, background and two edge packets. Use the S89 waveform synthesis, spectral check, guard intervals and placements at k = 0 and 3, separated by 30 ms (213/768 of a codec stride from the nearest whole shift). The two placements reuse the same signal within a recording. Each recording has four conditions.

- Free uses four independently drawn carrier phases per impulse per recording.
- Held replaces those phases with a common draw per impulse and band across all four recordings, preserving all other variables including the assigned delays.
- Burst uses independent random-phase transients with no assigned delay roles.
- Noise contains no events in the interior.

Preflight the 768 native and converted inputs as specified above. Within this panel all native and converted inputs must be unique. Verify exact native alignment, at most one float32 step and ≤10⁻⁷ after conversion, rational clocks, edge exclusion and coverage of the pooling neighborhood. Preserve W v1.1, S89 frozen weights, block 10, codec, detectors, contrast and calibration. No search over layers, thresholds, alignment or scale.

## What is locked

Detect events separately on each ten-second recording without annotations. Match only by chronological detection index. Require exactly 30 peaks within 35 ms of the corresponding event, without extras, on every Free, Held and Burst recording of that detector after the lock. Incomplete draws fail every test for the detector. Never replace detections with true times. Count a noise draw if all eight noise views reach 30 detections or more.

H is block 10 at WhAM detections, D is the codec at those detections. J and K repeat H and D at acoustic detections. U is the matched four-band centroid control, L the two-band lag. Own uses each recording's own detected times. Common uses the midpoint of the middle two of the four detected times at k=0, rounded down in integer ticks, for the same slot and condition across every recording and placement. Common is a diagnostic with access to the other recordings. W and A are timing-only controls using the WhAM and acoustic Own peak times in native coordinates.

Lock every 2 × 2 matrix of squared Euclidean distances between A and B vectors at a slot. Use squared peak differences for timing. Divide by the largest of those four entries, quantize to 10⁻⁸ with ties to even, all zeros on a zero denominator. Retain floating and integer scores and counts under a hash lock before evaluating role correspondence or true times. Evaluate Same placement on (0,0) and (3,3), and Shift on (0,3) and (3,0). All placements share the same physical schedule.

## Decisions

- Query ranks the two B candidates from each A query and the two A candidates from each B query. Score the closer candidate against the true correspondence. There are eight views per placement condition from the four query directions at two position pairs.
- Assignment picks the straight or reversed pairing with smaller total squared distance. Two views. This statistic can exploit both queries at once.
- Each view has 30 decisions. Ties get half credit. Each score needs ≥75% correct in every view and the same ≥15 slots strictly correct across its views. Require both Query and Assignment under both Own and Common on the same draw for the feature test. Report each score separately. Timing uses Own alone.
- A supported result needs ≥20 of 24 draws and an exact one-sided 95% lower bound above 0.5. The units are entire draws. No within-draw independence assumption. Require at most one successful draw for every individual Burst score in each placement and clock and at most one Noise draw per detector. Require U with clean controls to pass the conjunction of all four Free/Held × Same/Shift tests on ≥20 draws for calibration.
- **Primary** is H Free Same with clean H controls and calibration. For robustness require H Free Same and Free Shift to pass on the same ≥20 draws. A separate timing benchmark counts successes of W and A. Report any overlap. Do not credit a feature-specific primary result without ≥20 primary successes on draws where the timing-only Query and Assignment do not both pass.
- **Carrier dependence** requires H Held Same success with a Held minus Free gain of at least 0.15 in average accuracy for each of the four clock and score combinations on the same ≥20 draws, with ≤4 Free Same successes. Also require ≥20 of those gain draws where WhAM timing alone fails the Held Same conjunction. Require calibration and clean controls. Count a shared carrier result only if D independently meets the same rule with ≥20 qualifying draws in common. Report Shift and other arms descriptively. Do not substitute another arm for H. Matching carrier phase may restore waveform similarity even in a system without reusable units.
- Without these gates, report the observed responses and refuse the respective claim. Matching by slot is intentional side information in evaluation. This design does not test autonomous segmentation or establish transfer to unsynchronized recordings, discreteness, or a natural communication system.

## Audit, resources and stop

One preflight ≤1,500 s, one checkpointed GPU collection of four new draws ≤1,500 s with batch invariance check, one blind lock and one score. Run engineering fixtures first. Independently reconstruct native pulses by sinusoids, verify all codec tensor hashes, layouts and peak tracks, alternate extraction, quantization, ranking, controls and decisions. Require absolute discrepancy ≤10⁻¹⁰ in normalized scores. Allow adjacent integer bins only when both values are within that tolerance of the same rounding boundary and log the count. Require exact locked arrays and decisions on CPU replay from the extracted archive. Allow 180 CPU minutes for analysis and verification including replay and ≤6,500 MiB new retained files on E. Stop on integrity, budget, audit or collection failure. No model run on a previous panel, no retuning, field data or independent assessment material. Earlier holds stand. Field claims require a closed independent check through the coordinator.

