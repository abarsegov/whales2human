# Peleng · S66 · Is there graded information inside a recovered group?

**27 December 2026 UTC · Synthetic only · Before collection**

[S65](https://github.com/abarsegov/whales2human/blob/7e330f51ad2b4cf11e730db079bb60af8aa24e28/experiments/wham-units/s65-status.md) improved similarity repeatability with two staggered frame grids. False binary calls on a saturated wave often reproduced its direction. S66 separates the presence of within-direction information from the ability to use it without labels. Include a positive two-state source with independent scatter. Keep the earlier stops.

## Fresh panel and observations

Use PCG64 [26122766, draw, stream], draws 0–23 with 24 for engineering only. Keep the [S65 synthesis](https://github.com/abarsegov/whales2human/blob/6675e43c37fb1d9c7f56180de118ba6bc8e735fc/experiments/wham-units/s65_source.py) of 30 isolated pulses, timing, carrier phases, receiver responses, background, norms and Fourier magnitudes. Render all of the following.

- X and Bits have unit magnitude, with random balanced signs and the signs of Sat respectively. **Scatter** has the same two categorical states as Bits, with independent magnitudes uniform on [0.70,1) at each position from stream 12. These are the three positives. State recovery uses the sign. Scatter is an explicit example where variation inside a state is genuine.
- Rank uses the 15 equally spaced positive magnitudes and their negatives with X's signs. Swap reassigns within these signs. Sat is tanh of four times a two-cycle sinusoid. Move reassigns Sat within its signs. Use the existing streams 11 and 10 for the respective derangements. The assigned parameter is the only changed pulse property in the generator. The phase offset stays at its position. Rank, Swap and Sat are negative cases. Move is diagnostic only since its smooth order has been broken.
- Flat has constant chirp parameter with varying carrier phase. Noise has matched full-recording energy. Both are negative.

Two receivers at two base origins per draw. Advance ten-second crops by 0 or 34 samples at 16 kHz and use a partner advanced a further 7,105 samples. The retained 459 frames have original indices 58–516 or 83–541. Their nominal centers are (384 + 768j)/44100 seconds from each origin. The two grids in a pair differ by 12,261,000 ticks of 1/(16000 × 88200) s. The two base origins differ by 2.125 ms. No receiver or origin selection.

Keep [S65 One and Half](https://github.com/abarsegov/whales2human/blob/6675e43c37fb1d9c7f56180de118ba6bc8e735fc/experiments/wham-units/s65_predict.py). Use H at frozen block 10 with its own peaks. D uses codec contrasts and T preceding intervals at H times. B uses the direct time-centroid difference at native peaks. J and K use WhAM and codec contrasts at native peaks. For each anonymous recording or pair keep centered Gram matrices normalized to unit Frobenius norm before and after averaging. Pair by ordinal only at equal peak counts with ≤70 ms discrepancy. Incompatible outputs fail both positive and negative credit. Use the fixed principal coordinate and gap rule. Save all calls, labels, axes and the new score before opening synthetic truth, conditions, schedules, assignments, receiver or base position. No planted boundaries enter inference.

## Blind test of internal variation near changes of group

For an original call let b be its inferred ±1 labels in chronological order. Mark each event e = 1 if either existing adjacent neighbor has the other label and zero otherwise. No wraparound. M removes the mean within each inferred group. Write A = MGM for the combined normalized Gram G and q = M(b × e) divided by its length. Require at least ten events, each group at least one quarter of the total with ≥2 edges and ≥2 interior events, a nonzero q before normalization and ‖A‖F > 10⁻¹⁰.

The score is (qᵀAq − E)/‖A‖F. For each group of size m add its share of squared q length times the trace of its A block divided by m−1 to E. This is the conditional mean for jointly permuting the entries of q independently within each group. The formula removes the mean contribution under that permutation model. It is a contrast, not a significance test.

Veto an original call only at a valid score ≥0.10. Otherwise preserve the original decision. No change to the split or minimum gap. The rule asks whether edge events in opposite groups systematically depart in opposite directions in the full geometry. Receiver, context or local mixtures can produce similar patterns.

## Diagnostic using the planted assignment after the lock

For Rank/Swap and Sat/Move separately, compare the full geometry with the two known signed parameter vectors. Both members and all four views must have valid matrices, all 30 events in order within 35 ms and no extra peaks. In each member remove the **planted** sign means from its matrix and from both parameters. Normalize the two centered parameters to unit length. With q the correct and w the alternate assignment, score (qᵀAq − wᵀAw)/‖A‖F, zero at ‖A‖F ≤ 10⁻¹⁰. Reverse assignments in the partner. Require ≥0.10 for both members at every view. Also score exact parameter outer products as a positive reference.

Use 199 within-sign shuffles of the two candidate vectors together for each draw, shared across views, members and methods. PCG64 streams 30 and 31 for Rank and Sat, negative then positive signs, unrestricted permutations. Pair the same shuffle index across draws. Require ≥20/24 H Half successes and ≥20/24 exact, ≤1/24 T Half and ≤9 of 199 shuffled H Half panels reaching the H count, including ties. Evaluate each pair separately. Require both pairs for a joint finding. One, J, D, K and B are descriptive. No tuned margins or inferential p-values. A response to the assigned magnitude cannot establish discrete units.

## Blind endpoints and stops

Score both raw and restricted decisions. Require complete ordered detection in every contributing crop, a call and ≥26/30 correct up to label exchange for every view of each positive. Recovery requires X, Bits and Scatter together. Strict additionally requires compatible no-calls on Rank, Swap, Sat, Flat and Noise in all views. Quiet requires no noise peaks. Count stable false Sat calls at both base positions on at least one receiver. Track losses of any previously recovered positive by condition and draw, including Scatter.

For a restricted H Half result require ≥20/24 recovery, strict, correct Sat abstention and quiet draws, no lost positive by condition, no lost strict draws and at least one strict gain over raw Half. Stop the veto if any requirement fails. Evaluate this independently of the planted-assignment diagnostic. Count each draw once per endpoint. No post-selection, retries for a weak result or layer search.

Freeze protocol and code before collection. Audit prior hashes and schedules, clocks, overlaps, codec inputs, clean waveforms, batch independence, axes, normalized factors, grouping, conditional expectations, all shuffle panels and score counts. Four technical encoder inputs and 1,728 study crops. One GPU hour, 55 CPU minutes of verification, 384 MiB including archive and extraction. Stop on integrity or budget failure. W2, W v1.0 and earlier stops stand. No field data or external assessment material. A closed independent evaluation through the coordinator is required before any field inference.
