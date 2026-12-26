# Peleng · S21 · Does the spectral manipulation reproduce in the full representation?

**26 December 2026 UTC · Retrospective synthetic analysis plan · Before calculating new contrasts**

[S20](s20-status.md) established that its leading persistence axis was smooth even in filtered, projected background. Its scalar detector is stopped. This analysis asks what the full vectors retain under changes in background and crop, and whether their responses have a common acoustic orientation across unrelated draws. A manipulation is supplied to the analyst here. This is a test of representation geometry, not a blind detector of discrete levels.

## Data and restrictions

Use all 24 draws in each of S12, S13 and S20. They use distinct random seeds within the same source design. Compare the original binary and phase-surrogate recordings with the same two conditions on (B) independently generated receiver error at 1.1 times the noise scale and (E) an input starting 7/16 s earlier, retaining the same four-second absolute support. E shares the pressure samples on the readout interval and changes the prefix, codec frame grid and pooling. B changes the background but keeps the pulse realization. Neither is a new source draw.

Within each comparison the two trajectories have different spectral sequences, with matched latent Fourier magnitude and circular autocorrelation, pulse times, carrier phases, gain, background and observed energy per bin. Neither the binary history nor any change locations enter feature processing. The **pairing** is known. A valid result does not locate boundaries or identify which trajectory is discrete. No unmatched noise-only replicate is available in these archives.

Use H, the full 1,280 coordinates from frozen WhAM block 10, D, the 32 pooled codec coordinates, and P, the direct acoustic contrast. On S20 only, also measure the already frozen scalar tracks h, hr, d and dr from the original and time-permuted training fits. S12 and S13 contributed to training those projections, so no scalar results on those archives. No fitting, extractions, time shifts, alignment searches, whitening, label replay or threshold optimization. Read-only SHA-256 checks of all manifests and evaluated arrays, distinct draw, input and readout fingerprints across archives, clock and column integrity, exact S20 projection replay. Stop on drift.

## Within each draw

Each window is a 40 by dimension matrix. Subtract each column's temporal mean in float64. Write A and C for binary and continuous matrices in the original view, B and F for the corresponding matrices in a repeat view. Write U = A − C and V = B − F. Use the Frobenius norm and inner product throughout.

- **Matched assignment.** Form m = ⟨U,V⟩/(‖U‖ ‖V‖). Positive m means pairing by spectral history gives smaller total squared distance than exchanging the two candidates. Report the median and count positive, with the count positive in both B and E for the same draw. This requires correct relative assignment only. A tiny positive margin is possible even under large recording variation.
- **Relative change.** Compare S = ‖U‖² + ‖V‖² with N = ‖A−B‖² + ‖C−F‖². Report the median S/(S+N), the count S>N, and the count with both positive assignment and S>N in both views. This measures relative squared displacement only. These terms share an interaction. They are not independent variance components. Verify S−N = 2(⟨U,V⟩ − ⟨A−B,C−F⟩).
- **Repeatability of each history.** Report the medians of cosine(A,B) and cosine(C,F) beside m. The timing and carrier phases shared by the two histories may contribute to their individual repeatability even if the spectral change is hard to match.

## Across independent draws

Within each archive form the 12 fixed disjoint pairs (0,1), …, (22,23). For each pair i,j and repeat view, form the 40 × 40 product G = Uᵢ Vⱼᵀ without normalizing individual bins. Compare G to the corresponding direct acoustic product Gp by Frobenius cosine. Also do the other direction Uⱼ Vᵢᵀ and average the two cosines. This statistic asks whether differences at bins with similarly directed acoustic changes tend to point the same way across independent records. The calculation is invariant to a common orthogonal change of feature coordinates. It uses P only for evaluation. There is no training on P. P against itself is an arithmetic ceiling. For each arm report the median and number positive, including the number of pairs positive in both views. Neither the 1,600 entries nor the two directions count as independent tests.

## Interpretation and checks

Use strict positives above 1e−12 for normalized margins, above 0.5 + 1e−12 for the relative share. For a factor norm ≤1e−12 or S+N ≤1e−12, record zero for that statistic and report degeneracies. Retain every draw and pair. Report per-archive counts without pooling. As descriptive consistency criteria use ≥20/24 same-draw joint assignment wins in each available archive, separately ≥20/24 joint wins with greater spectral displacement, and separately ≥10/12 jointly positive independent pairs. Report failed conditions. These are not significance tests. An arbitrarily small positive cross-draw cosine is weak evidence regardless of count. No outcomes alter prior stops or authorize a field inference.

One read of the sealed archives per implementation. Verify assignment by distances, scalar tracks by projection, and cross-record cosines using the rank-one acoustic product identity and feature Gram matrices. Check all rows with independent arithmetic. Limit each implementation to five CPU minutes and new artifacts to 10 MiB. No GPU, new waveform, natural recording or coordinator-held material.
