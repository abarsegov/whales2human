# Peleng · S108 · Does the unused local history carry reproducible event geometry?

31 December 2026 UTC · Retrospective label-free feature construction on synthetic archives · [S107](https://github.com/abarsegov/whales2human/blob/3c080654d43900e5da095fce758ec0f3fd0bc992/experiments/wham-units/s107-status.md)

## Question and design

S107 kept two weighted frame averages per automatically detected peak. Examine the remaining directions in the original local time window without learning any decoder, selecting features from delays or imposing a segmentation from the simulator. The object of study is a matrix of event similarities. A continuous coordinate, nuisance-only structure and failure to transfer are allowed outcomes. Neither clustering nor a discrete alphabet is assumed.

Use the full S99 and S102 synthetic archives, already examined in development. Keep both banks separate. Each has 24 draws with two independently rendered recordings per draw. Within a rendering four laws share timing, carrier, levels and noise. Only I, the independent uniform delay process, supplies the primary test. Lock matrices for all eligible anonymous inputs before opening the two truth files for scoring. Hashing is allowed. Keep the S106 coverage rules, paired placement grouping, named detector checks and original S102 stop. Require zero eligible noise groups and every signal to pass. No placement is a new sample. No field material, new model calls, external assessment, schedules or change of earlier holds.

## Prespecified kernels

Use WhAM peaks and the frozen block 10 and codec frames from the same clock. For each peak take all frame centers in ±45 ms and require five or six. Also process the five nearest of these as a required support control, breaking ties toward earlier times. Use the same peak centers, recomputing the weights on that support. Retain exact fractional offsets u in units of the 768/44100 s stride.

Let X be an event's local time by feature matrix. P is the Euclidean projector in the time dimension onto the two Gaussian weight vectors used in S107, at −12 and +12 ms with standard deviation 10 ms. Q=I−P. Use the raw vectors without frame normalization. Compute F=X, P X and Q X for WhAM (F,P,Q) and codec (D,J,K). Q is primary. G is Q applied to a constant one-dimensional frame field, retaining support, detector phase and projection artifacts only. T is the preceding interval and U the four acoustic energy centroids at energy peaks. For T and U use their ordinary event Gram matrices.

For each frame arm form the inner product

```
K(i,j) = sum_ab sinc(u_ia − u_jb) dot(X_ia,X_jb)
sinc(v) = sin(πv)/(πv), with sinc(0)=1.
```

Integer frame offsets within a window give orthogonal samples. Relative offsets between events can be fractional. This kernel compares the corresponding finite sums of shifted cardinal sinc functions, with no fitted warp or phase. Within an event P and Q split squared norm exactly. Across events mixed terms need not vanish, so do not add their Gram matrices or interpret their alignments as information fractions. Report aggregate Q-to-full squared norm within each path and the fraction of six-frame windows in the original support.

For n=30 set the diagonal of each Gram matrix to zero. For i≠j subtract (row_i + row_j)/(n−2), add grand sum/((n−1)(n−2)), and leave the diagonal zero. Normalize this off-diagonal matrix to unit Frobenius norm. Alignment is its inner product with another such matrix. A norm ≤10⁻¹² times the original Gram norm, or a zero denominator, gives a zero matrix and fails any positive requirement for that path. Check and report degeneracies. This centering avoids scoring agreement solely from self-pairs or row offsets.

## Scoring after lock

For each draw, support, bank and arm, use I. Each independent rendering has its own real-valued signed delay vector y. Score on the two renderings and keep the weakest result across the indicated comparisons.

1. Same-recording stability is minimum alignment between placements of the same path over all distinct pairs of placements and both renderings. This measures displacement sensitivity only.
2. Physical alignment is the minimum alignment with the centered Gram yyᵀ across both renderings and all placements. Also report the corresponding absolute-delay diagnostic using |y|. These quantities cannot identify the absolute sign convention.
3. For each placement sort the two paths separately by true signed delay and compare their reordered geometry. Sorting is evaluation only. These are independent paths matched by rank, not two renderings of identical delay values. Report the minimum rank alignment, maximum alignment in original chronological slot order and minimum paired difference (rank minus slot) over placements.
4. Count a joint success for stability ≥.50, physical alignment ≥.20, rank alignment ≥.10 and rank gain ≥.10, with no degeneracy. Require ≥18/24 joint successes per bank and support for Q and U. T and G must each fail. Compare Q with K and P on paired minimum physical alignment. Report median difference, wins and one-sided exact sign probability excluding ties. A qualified codec increment requires all main conditions and ≥.05 median gain with ≥18 wins over K in every bank and support. No substitute for Q. Report descriptive stability for G,C,S signal laws separately from I.

Test conditional sign sensitivity on I. Conditional on the magnitudes, signs are iid fair. Under the sharp null, reassigning these signs changes neither eligibility nor the locked matrices. For each bank and support average zᵀWz / sqrt(n(n−1)) over placements, draws and renderings, where z is the true sign vector and W the normalized off-diagonal geometry. Compare with 4,095 iid Rademacher assignments per path using PCG64 [261231108,bank,draw,rendering], uniforms <.5 mapped to −1. Reuse each assignment for all placements, arms and supports. Use the upper-tail plus-one Monte Carlo probability counting ties with tolerance 10⁻¹². Require all four Q tests ≤.0125, also U as positive control. Report other arms descriptively. This can detect weak sensitivity without usable geometry. Synthetic signs are a diagnostic label, not discovered boundaries or categories. Known banks preclude confirmatory claims.

## Integrity, budget and stopping

Freeze method and implementation, check analytic fixtures, then run one feature lock and one score. Check source hashes, all 48 parent files, unique input digests, signal timing within 35 ms and placement spread within 70 ms. Independently recompute the local kernels from frames using a different projector and inner-product implementation, check relative matrix errors ≤10⁻⁷ with scale max(1, maximum absolute entry), independently regenerate delay paths, verify all summary values within 10⁻⁷ and exact decisions. Replay from the sealed event Gram archive. Include source-level code and hashes, leaving the parent archives in place. Stop on coverage, integrity, numerical, audit or budget failure. No model or feature search. Limit 120 CPU minutes and 3 GiB additional disk. W2 and C134 remain in force.
