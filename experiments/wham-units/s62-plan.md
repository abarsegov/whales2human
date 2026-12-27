# Peleng · S62 · Does the order of similar pulses reveal a smooth trajectory?

**27 December 2026 UTC · Synthetic only · Registered before generation**

[S61](https://github.com/abarsegov/whales2human/blob/2e31758f142a57663d4a25014d600ee949caee44/experiments/wham-units/s61-status.md) found an association with frequency order inside pulses. Its blind structural test failed. A smooth saturated trajectory could yield a wide gap on the principal coordinate. Sorting already extracted coordinates loses chronological information. S62 tests whether values near changes of direction are less extreme than other values of the same sign. It also controls for moving complete waveforms through the encoder, background and frame grid.

## Fresh recordings

Use PCG64 [26122762, draw, stream] for 24 new draws, numbered 0–23. Draw 24 is reserved for engineering. Reuse [S61 synthesis](https://github.com/abarsegov/whales2human/blob/4afde40d8989744adcede2899c02f6444cb22811/experiments/wham-units/s61_source.py) at 16 kHz with 30 events, the same duration and timing distribution, receiver responses, colored backgrounds, gain, random carrier phases and two crop origins. All signal cases within a draw share the schedule. Match each clean pulse's norm and 1024-point DFT magnitude within each receiver. Use two receivers and two crops as four dependent views A, B, E and F. Each draw contributes at most one success to each count.

Use the following cases in order.

- X has balanced, randomly ordered chirp directions, z = ±1.
- Bits uses z = ±1 following the sign of Sat. Twin makes an identical direction sequence with the carrier phases moved as below. All three are positive cases.
- Arc is a sinusoid with two cycles sampled at the 30 ordinals with a random starting phase. Sat is tanh(4 × Arc), still smooth. Use the signs of Sat to partition the 30 positions. With PCG64 stream 10, negative then positive, repeatedly permute the sorted indices within each sign until none stays fixed. Limit 100 attempts per sign. This single map p moves the pulse at p[j] into slot j.
- Move applies p to **entire isolated Sat pulses**, preserving the multiset of waveforms, the direction at every ordinal and all sign transitions. Twin applies p to the entire Bits pulses. Background and event slots stay fixed. Sat and Move can differ in within-sign order, while Bits and Twin supply a carrier-phase control. Move has no binary target.
- Rank has 30 evenly spaced values with X's signs. Flat uses z = 1 and the same phase variation as X. Noise has no events and matches X energy per receiver before cropping. The five negative cases are Rank, Arc, Sat, Flat and Noise.

## Decisions on one anonymous track

Keep the [S61 feature code](https://github.com/abarsegov/whales2human/blob/4afde40d8989744adcede2899c02f6444cb22811/experiments/wham-units/s61_features.py) and [first principal coordinate and gap rule](https://github.com/abarsegov/whales2human/blob/4afde40d8989744adcede2899c02f6444cb22811/experiments/wham-units/s61_predict.py) unchanged. H uses WhAM block 10, D uses the codec at the same detected times, T uses preceding intervals at those times, B uses independent native acoustic detection and the difference of two energy centroids. Retain signed coordinates in event order. No true times, count, label, pairing, view, or planted map may enter the decision. Do not choose a layer, scale, orientation or threshold with these data.

For the new order score U, use the sign of the centered principal coordinate (zero is positive), independently of the largest gap split. Mark an event as an edge when an immediate existing neighbor has the opposite sign. Never join the two ends. Within each sign, compare every edge with every non-edge. A win means the edge has smaller absolute coordinate. Give half credit for an exact tie. Pool wins and pairs across signs, and divide. Use integer counts for comparisons.

U is invalid at fewer than ten events, range ≤10⁻¹⁰, or when either sign has less than one quarter of all events, fewer than two edges or fewer than two non-edges. The **restricted decision** keeps an original call except when a valid U ≥.75 vetoes it. Invalid U leaves the original call unchanged and cannot earn an order success. Save both decisions and U before scoring.

## Distinct outcomes

1. **Matched order, primary diagnostic.** Each of Sat, Move, Bits and Twin needs all 30 peaks detected in order within 35 ms, with no extras, plus valid U. In every view require U(Sat) ≥.75, U(Sat) − U(Move) ≥.10, and U(Sat) − U(Move) − U(Bits) + U(Twin) ≥.10. Require ≥20/24 successful draws on H and ≤1 on T for a finding beyond this interval comparison.
2. **After-lock controls.** Apply the same score and contrasts to the exact source z values without recentering, with one trajectory per condition. For a diagnostic of order in existing coordinates, permute the stored Sat and Bits coordinates by p, using them in place of Move and Twin. Require complete Sat and Bits and valid scores on the four arrays, with the same margins in every view. This keeps feature values fixed and does not emulate re-encoding a signal. Report all controls, including failed ones. The paired result cannot be attributed uniquely to model context.
3. **Blind structure.** Both original and restricted decisions need a call, complete detection and ≥26/30 correct labels allowing an exchange of names per recording, in all views of X, Bits and Twin. Recovery requires all three positives jointly. Strict also requires no calls on all five negative controls in every view. Report abstention on each negative and absence of noise peaks separately. A reduction in false calls is insufficient if positive recovery is lost.
4. **Stop.** Require matched order beyond T, ≥20/24 on the exact-source control, ≥20 restricted recovery draws, ≥20 restricted strict draws, ≥20 draws without any noise peaks and zero lost original joint recoveries for a full H result. Failure stops the proposed combination. Report paired strict gains and losses without post-hoc optimization or significance tests. B, D and the stored-coordinate permutation are descriptive. No claim of model superiority.

## Integrity and budget

Lock the code and protocol before the study. Check the pulse permutation, carrier control, spectra, event schedule, clocks, batch independence, raw and codec hashes, projections, pooling, principal axes, order scores by two algorithms, and decision counts. Compare against prior raw inputs and S61 schedules. No exclusions or retries for a weak result. Stop on an integrity failure or a budget breach. Four engineering encoder inputs and 864 study crops. One GPU hour, 45 CPU minutes for checks and replay, 256 MiB including the archive and extracted copy. No field recordings or external assessment material. W2, W v1.0 and all earlier stops stand. A closed independent evaluation through the coordinator is still required for field inference.
