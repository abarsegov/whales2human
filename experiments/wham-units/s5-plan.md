# Peleng · S5 · Can a blind temporal projection expose changes hidden by raw distance?

**26 December 2026 UTC · prospective method on previously examined synthetic inputs**

[S4](s4-status.md) stopped every forecast comparison. A simple spectral statistic separated the generators. Raw WhAM block 10 vectors shared weak phase information across records, but squared steps poorly localized switches. Two explanations remain possible. The relevant directions may be overwhelmed by unrelated variation, or even a direction chosen for temporal coherence may lack sufficient detail. This analysis separates unsupervised discovery from accessibility with an acoustic training target. It cannot alter the S4 decision.

## Scope and leakage protections

Use only the 192 local S4 development caches for the same 16 matched draws, with the original implementation and file digests. No additional neural passes, layers, bin widths, waveforms, future targets, new draws, model updates or field data. The previous outcomes informed these choices. Four-fold cross-fitting on familiar examples is exploratory, not a fresh validation. The draw index is the unit throughout.

Hold out i modulo four in every family and every view together. Each fit pools 12 training triplets, all three families equally, using the 25 original four-second interiors per recording. No family indicator, schedule, mark, phase, generator period, future value or event boundary is a predictor. Never join interiors to form temporal pairs. Only the unperturbed training views may affect the fit. Do not supply held-out acoustic targets to hidden or codec projections at inference. Calculate all representations first, then open the octant annotations for scoring. Keep the one fixed paired split even for a negative result.

## One primary transformation

For H (1,280 frozen WhAM coordinates) and the matched D (32 pooled pre-transformer coordinates), find two directions of high lag-one correlation. Two is fixed from the known circular modulation geometry. This is not an estimate of the dimensionality or inventory of a natural source.

1. Subtract each 40-bin training window's mean vector. Form G, the mean outer product of all centered bins, and B, the mean symmetrized cross-product of neighbors within windows at one 100 ms step. Use float64.
2. Solve Bv = λ(G + 0.1 trace(G)/d I)v, using the two largest **algebraic** eigenvalues. Scale each direction to unit training variance under G. Do not select by eigenvalue size, sign or result. Project each held-out bin directly with the same fixed matrix. A constant translation cancels in all distances.
3. Fit a matched negative control by independently permuting bin order within every training window before computing B. Keep G and all test sequences unchanged. Use NumPy PCG64 SeedSequence([26122671, fold]), loops in ascending training component, family, window order, one permutation of 40 per window, shared between H and D. This targets the role of temporal order in estimating the projection.

## Separate acoustic accessibility check

Regress four log-band powers centered within each bin on raw H or D from the same training bin. Center predictors and targets by training means. Use multivariate ridge with the same relative diagonal loading 0.1 trace(G)/d, now using global training covariance. Fit one control to the same targets advanced by 12 whole windows modulo 25 within each training recording instead. This keeps the spectrum and bin position while disturbing alignment. Apply both maps to untouched held-out H or D. The four acoustic coordinates guide this second test. Even perfect reconstruction cannot count as label-free discovery. H and D differ in dimension and context. H is a deterministic function of the complete codes.

Score same-bin reconstruction in each original held-out recording as one minus squared error divided by squared error of the training-mean spectrum. Report median gain and count with gain above .10 and also above the rotated training control. Require 13/16 such records in each structured family to call spectral information accessible under this decoder. Give the same statistics on random marks. These are reconstructions of present acoustics, never forecasts. Also run all distance checks on the reconstructed vectors and on direct spectra as a positive control.

## Locked evaluation

Use the unchanged [S4b rule](s4-curvature.md) and its three-by-four confusion table, including abstention. Require 13/16 correct in **each** family and report counts of completely correct triplets. Apply [S4c local scoring](s4-local.md) to squared Euclidean steps in all outputs. Require 13/16 switched AUCs above .5 and above both matched placebo AUCs, with a median switched AUC of at least .70. Additionally require positive median paired switched-minus-smooth AUC differences in each earlier-crop, exchanged-receiver and added-noise subset. Report the identical three positions without perturbation. Scoring uses truth only for the switched schedule and the same schedule as placebo on its two matched counterparts.

Call blind temporal recovery here only when H meets all classification, localization and perturbation requirements and the H permutation control fails at least one of these. Also report the identical criteria for D and each acoustically trained decoder against its shifted control. Report paired triplet wins, ties and losses for H versus D in number of families correctly classified and in switched AUC. If D also succeeds, make no claim that a transformer was necessary. Never promote a reconstruction, partial success or a winning comparison to a discovery. If the positive control fails to reproduce the S4b and S4c spectral results to numerical precision, investigate implementation and withhold the decision.

## Budget and stop

One CPU run with at most 20 minutes of computation, 4 GiB of working arrays and 10 MiB of new result files. No refit after reading metrics. Stop and report any missing cache, unmatched draw, invalid shape, digest mismatch, degenerate variance, numerical failure or budget overrun. Allow correction of an implementation defect only with a dated account. Keep the full summaries locally and publish a compact synthetic ledger. Even a pass can describe only these engineered alternatives. New validation would need a separately designed challenge with unexamined inputs. All field and independent checks remain closed.
