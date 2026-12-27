# Peleng · S64 · What changes a decision when the crop moves?

**27 December 2026 UTC · Synthetic only · Registered before collection**

In [S63](https://github.com/abarsegov/whales2human/blob/2fe5513a0e458372f244c737a4ec3512024cb2ab/experiments/wham-units/s63-status.md), a 7,000-sample shift changed at least one WhAM gap decision in 20/24 scenes across eight cases. An intervention limited to four unanimous calls could not fix partial false calls. Here we separate two *approximate* causes of crop instability and test a change of event detector without using planted boundaries. No previously stopped rule is reopened.

## Four crops of exactly the same recording

Use PCG64 [26122764, draw, stream], draws 0–23 and engineering draw 24. Reuse [S63 synthesis](https://github.com/abarsegov/whales2human/blob/c0ff493907a65be13510682f12967caeb0137023/experiments/wham-units/s63_source.py) with this new epoch. Keep X and Bits as binary direction sequences, Rank as the finite graded control, Sat as a saturated smooth trajectory, Flat as the constant control and Noise as matched colored noise. X shares signs with Rank and Bits with Sat. Thirty impulses per signal, two receivers, 16 kHz. The two permuted cases are omitted from model collection. New scenes only.

Use four ten-second crops of each waveform starting at 16,000 minus s native samples. The original frame clock has 575 centers at 768 + 1536j codec samples (44.1 kHz). Compute absolute times exactly, retain the last 459 centers in [2,10) seconds and use the corresponding original frame indices. Each native sample has 88,200 ticks. Check all six native overlaps and both independent clock implementations. An origin is needed for timekeeping, never to choose a rule.

| s | Frames inclusive | Earlier than s = 0 at equal retained row, ticks |
| ---: | --- | ---: |
| 0 | 58–516 | 0 |
| 34 | 58–516 | 2,998,800 |
| 6,966 | 83–541 | 1,200 |
| 7,000 | 83–541 | 3,000,000 |

Short edges advance by 34 samples (2.125 ms), changing the frame placement while keeping almost all exterior context. Long edges advance by 6,966 samples (435.375 ms), nearly preserving frame placement because 25 hops differ by about 0.85 microseconds. Long edges change context and frame indices. The 0–7,000 diagonal is the original combined shift. Also report the opposite diagonal. Neither edge holds the other factor exactly fixed. Resampling, encoder behavior, frame indices and context can interact.

## Fixed observations and decisions

Keep [S61 detection, ±12 ms contrast pooling](https://github.com/abarsegov/whales2human/blob/4afde40d8989744adcede2899c02f6444cb22811/experiments/wham-units/s61_features.py) and the [single-recording gap rule](https://github.com/abarsegov/whales2human/blob/4afde40d8989744adcede2899c02f6444cb22811/experiments/wham-units/s61_predict.py) unchanged. H uses WhAM block 10 with the frozen projection detector. D uses codec contrasts at H times, T uses preceding intervals at those times. B uses native energy peaks and a two-band centroid difference. J uses the same WhAM contrasts at the peaks detected independently by B. K uses codec contrasts at those same native peaks. J and K receive no centroid values. Store single-recording inner products, clock and event traces. Lock predictions on anonymous tracks before opening conditions, shifts, receiver, pairings, counts, times or signs from the generator. No multi-view vote, veto, threshold adjustment or layer search.

## Two distinct sensitivity measurements

1. **Decisions.** For each receiver and case, use the four binary calls in shift order. Count flips on the two short edges and the two long edges. Count patterns varying exclusively along each factor, checkerboards, a single different corner and constants. Verify short minus long equals twice the difference in exclusive counts. The primary scope uses X, Bits and Sat jointly, two receivers, 12 edges per factor per draw. Also report all six cases and each case separately. A draw favors a factor if it has strictly more decision flips, with ties retained. Report replication of any diagonal flip per draw. Attribute dominant decision sensitivity to a factor only if at least 20/24 H draws favor that factor, at least 20/24 H draws have a combined diagonal flip and at most one B draw has any edge flip, all in the primary scope. Otherwise leave decision dominance unresolved.
2. **Geometry before the gap.** For each of X, Bits and Sat on both receivers require complete peaks on all four crops, in order within 35 ms with no extras. Use ordinals only after this check. Double-center each local Gram matrix and divide by its Frobenius norm (invalid at ≤10⁻¹⁰). Drift on an edge is one minus the Frobenius inner product of the two normalized matrices. Independently verify by half the squared distance. Average 12 edges per factor within the draw. An incomplete or invalid draw cannot succeed. A factor wins if its mean drift is at least twice the other and exceeds it by ≥0.02. Require ≥20/24 H wins and ≥20/24 valid B draws with both drifts ≤0.02. The same H direction must meet its own gate on J for evidence that this sensitivity persists with independently detected times. Report D, K and T descriptively. These tests do not identify a specific network mechanism. A geometry effect alone cannot explain a discrete decision.

## Structural check and stopping

For each arm separately require recovery of X and Bits jointly in **all eight** receiver/crop views. Each must call, have complete detection and ≥26/30 correct allowing label exchange within a recording. Strict also requires abstention on every view of Rank, Sat, Flat and Noise. Count no peaks on Noise separately. A candidate J result requires ≥20/24 recovery, strict and quiet draws, with no lost H joint recovery. Report H and J paired changes. No rescue by selecting a different subset, by counting silence as success or by using the planted anchors. Failure stops the proposed detector change. Differences from S63 include the additional crops, different control set and lack of a veto.

Keep every draw, count no dependent view as a replicate and publish failed controls. No significance tests or retuning. Check waveform composition and signs, previous input hashes and schedules, exact ticks, codec input hashes, batch independence, detector and native timing, pooling, axes, edge counts, independent drift and score reconstruction. Stop on integrity or budget failure. Four technical encoder inputs and 1,152 study crops. One GPU hour, 45 CPU minutes of replay and checks, 320 MiB including the archive and extraction. No field recordings, labels or external assessment material. W2, W v1.0 and prior stops stand. Field inference requires independent closed evaluation through the coordinator.
