# Peleng · S87 · Do distance changes localize a known acoustic intervention?

29 December 2026 UTC · Retrospective synthetic diagnostic · Frozen before computing the new statistics

[S86](https://github.com/abarsegov/whales2human/blob/3215c5118d38abd371a334d953cc0ceea1a66acc/experiments/wham-units/s86-status.md) found complete detection but no reliable ordering from the selected frozen WhAM readout. Here separate three questions. Can the difference between two recordings locate which events changed? Does it survive changing their relative placement? Can a single recording identify the inner events by centrality alone? None of these tests establishes a discrete inventory.

Use all 24 S86 draws with two reordered recording contexts and placements 0 and 192. Earlier results are known. No new inference, selection, training, layer, bandwidth or peak search. Only the sealed synthetic archive is eligible. Score each arm separately. H is the primary frozen block 10 contrast at WhAM peaks. D is the codec at those peaks. J and K use the respective features at automatic acoustic peaks. U uses four-band energy centers, B uses the broad delay contrast and T the nearest detected interval. All conditions inherit their frozen automatic detections. No times or roles from the simulator enter the readout.

## Scores locked before opening event labels

Check the S86 seal and output ledger and all checkpoint hashes. Recover the anonymous recording layout from the original input permutation seed. Require 30 monotonically ordered detections for every Probe, Binary and Burst recording, as previously reported. Noise has no true events and cannot give an event localization score. Pair events only by position in detection order within a context. For each recording recover the ordinary Euclidean distances d from its compact feature vectors. Orthogonal reductions preserve within-record distances. Never subtract feature vectors in different coordinate systems. Avoid individual rescaling of records in the paired comparison.

For an event i, take the median over its 29 peers j of |d₁(i,j) − d₂(i,j)|. Divide by the largest distance over both records. A zero denominator yields all ties. The score is invariant to a common change of units. There are 14 changed events, so an unchanged event still has 15 unchanged peers. The median can react to contextual changes in those peers too. It cannot uniquely attribute a distance change to one endpoint.

Freeze the following comparisons. Each uses four views, ordered by placement and then receiver, except Shift which uses the two receivers once each.

- Pair, the primary test, compares Probe and Binary at identical placement in the same recording context. Only the 14 inner events were physically modified before downstream processing.
- Cross uses Probe at one placement against Binary at the other, retaining the same recording context and ordinal correspondence. This tests dependence on exact placement.
- Scramble uses Burst versus Binary at the same placement. Every event is replaced and inner roles are fictitious.
- Shift compares the two Binary placements alone. Inner roles are fictitious.
- Single uses Probe alone. Its fixed score is **minus** the mean squared distance from i to its 29 peers divided by the largest squared distance in that recording. This is equivalent in rank to closeness to the recording centroid. Use the same score separately on Binary and Burst as OneBinary and OneBurst. No pairing or simulator matching enters these scores.

For the four paired comparisons also score W and A, the absolute displacement of the WhAM and acoustic peaks respectively, in S86 integer ticks. The clocks already align the two placements. A displacement can carry the intervention by itself. Compare the primary arm to both of these cues before interpreting specificity. Record the whole normalized edge change matrix for Pair to summarize after the lock. Round all dimensionless scores and edge changes to multiples of 10⁻⁸ with ties to even. Do not round peak ticks. Lock the scores and edges prior to reading simulator metadata.

## Evaluation at the draw level

After locking, verify the permutation, reproduce signed roles, schedules and order from the S86 seed, and check one-to-one correspondence in time order within 35 ms with no extras. Stop on any discrepancy. Each of the 14 changed events competes against the eight unmodified anchors of the same sign. There are 112 comparisons, equally weighting changed events and signs. For each view report the fraction with higher changed score, giving half credit to ties (within-sign AUC). Also report the fraction of the **same identity comparisons** strictly correct in all views. No partial credit in the latter. Compare views by identity only at evaluation.

A draw passes if every view reaches AUC ≥0.75 and at least 56 of the same 112 comparisons are strictly correct in all views. A method requires ≥20 of 24 passing draws and a one-sided exact 95% binomial lower bound above 0.5. Treat each draw as the unit. The bound describes this generator and does not account for past exploration. Report mean AUC, mean minimum view AUC, mean joint fraction, ties and counts. Report the median normalized Pair edge change for changed–changed, changed–anchor and anchor–anchor pairs within each draw and the median across draws.

- Require fewer than 20 passing draws on Scramble and Shift for the paired claims, and separately on OneBinary and OneBurst for Single. These controls are arm-specific. B, T, W and A may respond physically to the intervention. Do not require them to be silent on Pair.
- Require U to pass Pair, Cross and Single with clean controls. Stop substantive interpretation on failed calibration. A shared Pair response needs H and D both to pass with ≥20 overlapping draws. A placement-robust response needs ≥20 draws passing both Pair and Cross within the same arm, with both conditions passing overall.
- An incremental gain over peak displacement requires a passing Pair method and ≥20 draws that pass Pair and exceed **both** W and A AUC by ≥0.05 in every view. Report for H, D, J, K, U, B and T. This compares particular scores, without controlling all timing pathways. A matched timing-only intervention on fresh signals would be needed to isolate those pathways.
- A paired result cannot qualify a single-recording result. Even a single-recording success is conditional on this synthetic design and tested statistic. The primary question remains localization by H on Pair.

## Integrity and stop

Check exact fixtures for a two-level tie, an inward movement, reversed ordering, a common translation and independent orthogonal coordinates, event permutation, tie credit and threshold edges. Independently reconstruct scores, edge summaries, identities, counts, control flags and decisions. One lock, one score, verification only. Stop on failure of integrity, coverage, budget or audit. Limit to 60 CPU minutes and 400 MiB additional files including extracted replay. No post hoc rule changes. All prior holds stand. Any biological interpretation requires separate closed evaluation through the coordinator.
