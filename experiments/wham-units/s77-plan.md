# Peleng · S77 · Blind geometry of matched signs, graded delays and a circle

27 December 2026 UTC · Synthetic development · Before collection

[S76](https://github.com/abarsegov/whales2human/blob/3e45d3e4b72838b5b21b016dfab3b5b751fe048d/experiments/wham-units/s76-status.md) could track a known delay yet failed to recover two delay values at matched variance. Here we test a different readout on fresh synthetic data. It uses the full similarity matrix to check both the spread of event radii and concentration along one direction. The old gap rule remains frozen as a comparator. No reanalysis of prior WhAM matrices, fitting, parameter selection or reopening of earlier stops.

## Panel

Use PCG64 [26122777, draw, stream]. Draws 0–23 supply 24 paired draws, each with two independently synthesized recordings with different timing, phases, amplitude, backgrounds and permuted order. Draw 24 is reserved for engineering. Keep the [S76 design](https://github.com/abarsegov/whales2human/blob/d64fadc6c75682ae98799fcb0e9f172f5dc75440/experiments/wham-units/s76-plan.md) with its calibration reference, X (two delays at ±5 ms), Match (two at ±5√(899/2700) ms), Rank (30 evenly graded odd values scaled by 5/30 ms), Flat (constant), Burst (30 classless noise transients) and Noise (background alone). X, Match and Rank have the same ordered signs within recording.

Add Ring before Noise. In each event let p = (−1, 1, 1, −1) and h = (−1, 1, −1, 1) in frequency order. The four delays are 5√(899/2700) × (p cos θ + h sin θ) ms. Take θ = 2π(j + 1/4)/30 for a random permutation of j = 0,…,29 from stream 30, reordered with the other events in the second recording. The two axes are orthogonal. Every point is at the same distance from the center as a Match point, with equal mean squared band delay. Ring samples a continuous curve in two dimensions. Rank probes one dimension. Neither covers all continuous laws.

## Collection and locking

Keep S76 continuous ten-second placements k = 0, 64, 128, 192 at 10 ms per unit, three whole-record rotations 0°, +120°, −120°, four exact clocks, 459 retained frames and S75 pooling. Shuffle 4,032 inputs and 336 groups with engineering streams 79 and 80. Pair events strictly by ordered detector times within 70 ms, requiring equal counts ≥10 across all 12 views and within each rotation quartet. No source counts, times, sign ordering or labels in the readout. No matches between recordings.

H is frozen WhAM block 10 at its own peaks. D uses the codec at these peaks. J and K use the same representations at acoustic peaks. U uses four-band acoustic time centroids, B two-band delay and T the preceding interval. At each rotation K4 averages the four normalized centered event Gram matrices. V4 computes similarities after averaging centered scaled vectors of each event across placements. Combine the three normalized rotation matrices with equal weights and normalize again. Keep the shared-coordinate product checks and norm veto of S75. H V4 is primary. Lock all 4,704 matrix slots, old splits, new decisions, direction candidates and geometry statistics before scoring.

## Geometry

For n detected events, let G be the normalized centered similarity matrix and P = I − 11ᵀ/n. Remove only the scalar part on the centered subspace with C = G − P tr(G)/(n−1). A missing G or ‖C‖_F ≤ 10⁻¹⁰ yields no statistics and no call.

- R = n(n−2)/(n−1) × Σᵢ Cᵢᵢ² / ‖C‖²_F measures variation in squared radii.
- L = (n−1)/(n−2) × λmax(C)² / ‖C‖²_F uses the largest algebraic eigenvalue.
- A candidate uses signs of the leading eigenvector of C, oriented with the first sign positive. Require an eigengap >10⁻⁸ and every absolute coordinate >10⁻¹⁰. Record it even when the final rule abstains.
- The new rule calls only if the candidate exists, both sides contain ≥20% of events, R ≤0.40 and L ≥0.75. No source-based direction choice. Retain the S76 blind split as a separate comparator with no selection between rules.

For G proportional to a zzᵀ + bP, a>0, b≥0 and z centered with unit norm, R = nΣ zᵢ⁴−1 and L = 1. At n=30, balanced signs and the graded probe have R = 0 and about 0.7973 respectively. A uniform circle also has R = 0 while L = 27/56. The two cutoffs approximate midpoints between these ideal probes. Anisotropic and event-dependent nuisance can change both quantities. Equal radii alone cannot identify two types. These calibration examples are mathematical checks, outside the study panel.

## Scoring and stops

All claims use 24 draws. A complete event-bearing recording needs a usable matrix and exactly 30 ordered detections within 35 ms of known event times on every view without extras. A pair requires both recordings. X and Match each need at least 26/30 correct assignments up to label flip in each recording. Rank, Flat, Burst and Ring require complete abstention. Noise requires no call. Count a split in either recording of a negative condition even when coverage fails. Report peak counts and matrix availability.

1. **Controls.** Require the new U rule to pass all seven conditions jointly in ≥20 draws per method, with no usable background-only matrices. On X and on Match require ≥20 complete pairs and ≤1 recovery per method for each of B and T. Control failure stops substantive claims.
2. **Blind discrimination.** Require H V4 to pass all seven jointly in ≥20 draws and have ≤1 false split draw on each negative condition. A gain over the old V4 rule also needs ≥12 joint wins and ≤1 reverse win. Report joint counts for both rules, with no fallback. A shared claim requires D to pass the corresponding criterion. J and K are descriptive.
3. **Geometry checks.** Require R(Rank)−R(Match) ≥0.20 for the radial contrast and L(Match)−L(Ring) ≥0.125 for the directional contrast. Assess each separately, requiring both recordings in ≥20 complete paired draws per contrast. Report the number meeting both contrasts together. Report medians of complete draw means of R and L and counts passing the radial threshold in both recordings, including Ring. These are descriptive of representation geometry and cannot replace blind discrimination.
4. **Candidate diagnostic.** Count pairs in which ungated direction signs agree with ≥26/30 planted signs in both recordings on X, Match and Rank separately. A candidate sensitivity claim requires ≥20/24 on both X and Match, with Rank always shown. Agreement with signs of a graded series confers no discovery credit. No reinterpretation of candidates as decisions.

Check 55,954 prior native fingerprints, 552 prior schedules, 48 new schedules, clock placement, source moments and spectra, event and rotation checks, batch companion independence, 336 layouts, 24 checkpoints and native and converted hashes. Independently reconstruct sources and compare centered-subspace calculations with direct eigendecomposition. Check matrices, statistics, decisions and scores. Use S76 tolerances, product tolerances 10⁻⁹ relative and 10⁻⁸ absolute, 10⁻⁸ absolute on R and L, identical decisions. Test on engineering and artificial matrices before collection. Stop on integrity or budget failure. Budget 4,032 study plus four engineering inputs, 115 minutes collection, 165 CPU minutes of verification and 2,700 MiB including checkpoints, archive and extraction. No retry on weak results. W2, W v1.0 and earlier stops stand. No field or independent assessment material. No transfer or biological claims. Field inference requires independent closed evaluation through the coordinator.
