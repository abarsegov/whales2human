# Peleng · S79 · Does the leading axis follow an intervention on delay?

28 December 2026 UTC · Synthetic development · Before generation

[S78](https://github.com/abarsegov/whales2human/blob/633b2f8251efc0912b93fa5eda3586ffad23366d/experiments/wham-units/s78-status.md) recovered signs under both matched binary and steep continuous delays. Those stimuli shared sign order, timing, phases and background. We now intervene on one factor at a time. We also ask whether a graded delay is represented *within* each sign after removing the two sign means. Recovery of an imposed parameter does not establish discrete generating states.

## New paired panel

Keep the [S78 clocks, detector, contrasts and three rotations at four placements](https://github.com/abarsegov/whales2human/blob/56b534ca2ff896045ad5b30acbcd0233a82b785c/experiments/wham-units/s78-plan.md). Use PCG64 [26122879, draw, stream], 24 draws, two recordings per draw. Engineering draw 24 stays excluded. Each recording has independent timing, amplitude, phase and background with the second recording in permuted order. There are 30 events per event condition. Retain the original S78 streams for the reused parameters. Neither labels, times, order nor condition names enter the readout. The unit of replication is a paired draw.

Use signs s = sign(u) of the 30 shuffled midpoints u of [−1,1]. With p = (−1,+1,+1,−1), set band delays to p times the following signed values in ms. Let b = 5√(899/2700), y = tanh(8πu) and h = b y / rms(y). **Match** uses b s, **Sharp** uses h. Sharp remains a continuous counterexample on this finite grid, including any rounding ties in the tails. Both curves have the same second moment and sign order. Run each family in four conditions.

| Intervention | Binary | Steep | Change from its family reference |
| --- | --- | --- | --- |
| Reference | Match | Sharp | None |
| Reassign sign | Swap | Switch | Invert both signs at seven of the 15 magnitudes of u. Preserve each absolute delay. |
| Redraw phase | Phase | SPhase | Replace all event-by-band phases. Keep delay, amplitude, times and additive background. |
| Redraw background | Back | SBack | Replace interior additive noise with a fresh realization. Keep the events and fixed end packets. |

Use the first seven indices of stream 11's permutation of 0…14 in increasing magnitude coordinates. Exactly 14 positions change and both sign schedules remain balanced. Phase and background interventions use streams 100v+12 and 100v+13 respectively for recording v. The corresponding binary and steep conditions share their perturbation. Add **Rank** (5u), **Flat** (fixed delay), **Burst** (random-phase transients) and **Noise** (energy-matched background alone). Ref only calibrates the acoustic manipulation. The same waveforms must never be reused from previous draws or studies.

## Freeze and integrity

Exclude 64,378 previous native input fingerprints and 648 schedules including S78. Before loading the weights, hash all 6,912 native inputs and WC-01 outputs, verify the independent synthesis, sign reassignments, phase and noise controls, energies, clean band centroids, all 576 guarded layouts, rotations and clocks. Retain the unaltered displacement veto. Aligned unrotated native samples must be identical. Converted samples may differ by at most one float32 step and at most 10⁻⁷ absolute. Seal this manifest before inference. Stop on any failure without replacing a draw or scoring a partial panel.

Freeze WhAM block 10 at WhAM peaks with V4 as primary H. D uses codec features on the same peaks. J and K repeat them on acoustic peaks. U is the matched four-band centroid, B the broad two-band delay, T the preceding interval. Retain K4 as descriptive. Reuse the S78 readout unchanged apart from dimensions and file names. Randomize input and group indices by engineering streams 81 and 82. Require equal ordered counts ≥10 within 70 ms across placements and all 12 views. Lock all 8,064 slots including Gram matrices, candidate signs, R, L, F, geometry calls, final decisions and the old largest-gap rule before using truth. No matching across recordings for inference.

## Endpoints and stopping rules

All comparisons count paired draws out of 24. A usable event recording has a valid matrix and exactly 30 ordered peaks within 35 ms of their true times without extras in all views. Missing events, candidates or required contrasts cannot count as successes. Use A(x,y) = max(number equal, number different) on 30 signs. Score both recordings separately and require both to pass. Calls count as false splits on negative conditions even with incomplete coverage.

1. **Calibration.** In each pooling mode require U to pass the eight non-steep conditions jointly in ≥20 draws, ≥20 complete pairs on each steep condition and no usable Noise matrix. B and T each need ≥20 complete pairs and ≤1 correct paired split per binary condition. If calibration fails, stop substantive claims. The four steep conditions stay in every primary discrimination score.
2. **Blind discrimination.** Use R ≤0.40, L ≥0.75, at least 20% on each side and F ≥0.40. Require a split with A ≥26 against the assigned signs on each binary condition and full abstention on all others. Require all 12 together in ≥20 paired draws and ≤1 false-split draw on each negative. Report S76 and geometry-only counts separately. No alternative rule may rescue failure.
3. **Intervention diagnostic.** For each family, the reference and reassigned candidate must each have A ≥26 against their own schedule and an advantage of ≥6 matches over the other schedule. For each phase or background comparison, require both candidates to reach A ≥26 on the correct schedule and to agree with **each other** at ≥24 positions. Report the three tests separately, the median paired mean agreement with reference after each change, and the conjunction of all three. The family passes at ≥20 joint draws. Report simultaneous success across both families. This criterion concerns sensitivity and stability of the ungated direction only. Report recovery against the original sign order on Flat and Burst as fixed negative checks. Require ≤1 such draw for each before claiming intervention sensitivity. U must pass both families and these checks as an intervention control.
4. **Within-sign magnitude diagnostic.** Only after the lock, orient the unit leading coordinate v towards s, requiring |v·s| >10⁻¹⁰. Subtract separate means for positive and negative s from v and the signed target, then take the signed cosine of these two residual vectors. Require both norms >10⁻¹⁰. Use u on Rank and h on Sharp. Compare with the corresponding target applied to Match, which is constant inside each true sign by construction. For each target require correlation ≥0.40 in both recordings in ≥20 draws on the graded case and ≤1 such paired hit on Match. Require ≥20 complete pairs on each side, including the null. Report median within-draw means. Require U to pass this diagnostic for the respective target before interpreting H. A missing null cannot establish specificity. These target-informed comparisons cannot be used for discovery.

Report all counts for H and D. A shared claim requires both to pass the corresponding threshold. No formal superiority test or threshold search. Keep differences, changed and unchanged counts descriptive. No inference about unseen continuous laws from a finite grid.

## Budget and verification

One input preflight ≤60 minutes, one model run ≤190 minutes including four engineering inputs, verification ≤250 CPU minutes, disk ≤4,600 MiB including checkpoints, archive and unpacked replay. Test the excluded draw and artificial arrays first. Reconstruct both hash sets, validate all checkpoints, counts, clocks, detector peaks, products, matrices, candidates, statistics, decisions, interventions and summaries with separate calculations. Keep product tolerances of 10⁻⁹ relative and 10⁻⁸ absolute, statistics within 10⁻⁸ absolute and identical decisions. No retry after a weak outcome. W2, W v1.0 and all prior stops remain. No field or independent assessment material. Any field inference requires a separate closed evaluation through the coordinator.
