# Peleng · S104 · Learning a direction from reproducibility alone

31 December 2026 UTC · Registered retrospective diagnostic · [S103 evidence and limits](https://github.com/abarsegov/whales2human/blob/c05c645be11f629e9e0c9b9493ffaa5488e53beb/experiments/wham-units/s103-status.md) · [S102 stop](s102-status.md)

**Question.** Does the most reproducible regularized linear projection of anonymous event features track a physical delay when the same events move across a frame grid? A stable projection may follow timing, carrier or shared background. Remove those common effects in a paired diagnostic after freezing the readout. A second question is whether this particular readout can separate a discrete transition from smooth temporal dependence.

Both synthetic archives are known development data. This study changes the fitting objective once and does not select a runner-up. S99 is a placement-transfer diagnostic with known earlier results. No independent replication, field assessment or reopening of S102.

## Data and lock

Use S102 placements k=0,64,128,192 for fitting in one recording fold and testing on the other. Apply the same training-fold axes to the corresponding test fold of S99 with k=0,3 (30 ms shift). Reverse folds. Use 24 paired draws in each bank. Keep all four signal panels G, C, S, I and matched background N. Within each rendering, four delay laws share nominal event times, carrier phases, noise, levels and edge packets. The event delay itself is uniform on [−5,+5] ms. G has a sign jump, C a Gaussian copula, S a smooth transition with two matched population moments, I independent marks. These short synthetic trajectories do not represent encounters.

Rebuild eligibility from archived time arrays, with at least ten strictly ordered detections per recording, equal counts across both detectors and every placement, and ≤70 ms spread at each ordinal position. Include every eligible anonymous training quartet, even eligible noise. Only fold and placement grouping and matched, centered features enter the new fit. No panel or draw pairing, known boundaries, true times, target marks or temporal lag statistic enter the fit. Use detected events only. No held-out origin, scale, sign or direction search. Lock axes and per-position projections before opening synthetic truth. Verify original archive hashes, distinct native and converted inputs, original S102 stop, and S103 ledger and prediction lock. Named per-position counts only. After lock require 30 events and every detector within 35 ms of truth on every signal input. At most one eligible noise group per bank and fold for a positive claim.

## Single reproducibility criterion

For each recording, center each raw placement matrix separately across its events. Divide all four by the square root of their mean squared Frobenius norm. Let X_j be these training matrices, M their mean, and take equal recording averages of

```
T = (1/4) Σ_j X_jᵀ X_j
A = (1/12) Σ_{j ≠ k} X_jᵀ X_k = (4 Mᵀ M − T)/3.
```

Select the single leading generalized eigenvector of A against T+λI, where λ=tr(T)/dimension. The ridge is one mean coordinate energy in every representation. Normalize in Euclidean norm and make the largest-magnitude coordinate positive. Require a positive leading eigenvalue and, for dimension >1, a relative top gap >10⁻⁹ times the spectral radius. The scalar case uses its only axis. Stop on degeneracy. Report the leading value, gap, ridge and unpenalized training ratio. The criterion is invariant to a common event permutation within each quartet. It never joins neighboring events.

For testing, project a single placement after within-recording column centering. The remaining placements are needed for event eligibility and evaluation only. Use H (primary WhAM block 10, WhAM peaks), D (codec, same peaks), J and K (same block and codec at energy peaks), U (native four-band centroids), T (preceding interval). Each uses the same objective. P denotes the already frozen adjusted WhAM axis HR from S103 applied as before. L0 is the centered true delay after lock. No substitution of a descriptive arm for H.

## Paired falsifier for shared acoustics

After lock form a four-law by 30-event matrix per placement in each draw and fold. Subtract the within-law event mean and then, within each event, subtract the across-law mean. Apply the same double centering to physical delays. Any additive effect identical across laws at an event cancels, as does any constant law offset. Detector and waveform interactions can remain. Flatten the 120 entries in the same order for scoring. The laws supply matched contrasts, never 120 independent trials.

For one draw require simultaneously (a) minimum residual concordance across placements ≥.80, (b) weakest absolute residual Pearson correlation with true contrasts across placements ≥.70 and (c) residual energy fraction ≥.25, computed over all placements relative to the law-centered scores before subtraction. Require the correlations to share one sign across placements within that draw. A residual norm ≤10⁻¹² times its law-centered norm makes that comparison undefined and fails the draw. If a whole denominator vanishes, fail the affected check. Report medians over defined values, availability and successes. H and U must meet all three requirements in at least 18/24 draws each in every bank and fold. T must fail. This is a diagnostic for physical information after the shared contribution is removed. It cannot supply a discovery algorithm based on known law pairing.

## Decision rules and limits

Use the same concordance 2a·b/(||a||²+||b||²), order statistics and resolution definitions as [S103](s103-plan.md). For each bank and test fold report:

* Stability needs minimum single-position concordance ≥.80 in ≥18/24 draws for each of G,C,S,I, also across the two opposite-phase averages in S102. Show the weakest of all three disjoint pair partitions separately. Report paired changes in minimum single concordance on I versus P, median pooled norm ratio and exact one-sided sign probabilities excluding ties. Require at least .10 median gain, ≥18 wins and ≥.50 retained median norm. Compare H to J descriptively.
* Physical recovery on I requires every placement to reach absolute r≥.70 with delay in ≥18/24 recordings, and sign agreement ≥.80 under one orientation per fold and bank (half plus half the absolute mean sign product across all events and placements). H and U must pass and T must fail throughout. For transfer also require the signed mean products for H to agree in sign between S102 and S99 under the same training axis. No reorientation at transfer. A robust mark requires stability, gain, retained norm, noise, physical recovery, signed transfer and the paired falsifier above. Increment over D requires a robust mark plus a median paired gain ≥.05 in weakest individual absolute r on I and a one-sided sign probability <.05 everywhere.
* Evaluate S103 order and specificity unchanged at the original placement and on the pooled score. L is normalized negative adjacent dependence, B its sign version and Q=B−L. Require mean L≥.20 for G,C, mean Q≥.05 on G and ≤−.05 on C, Q(G)>Q(C) in ≥18/24, and absolute means of L and B ≤.10 on I. H,U,L0 must pass and T fail. Also require Q(G)>Q(S) in ≥18/24 for H,U,L0 and no joint mean L≥.20 and mean Q≥.05 on S. For the original placement center and divide by √(3 mean square) within a recording. The |value|≤1/40 flag needs precision and recall ≥.50 for true absolute delays ≤125 µs pooled across the four laws in H. This mixed-panel diagnostic differs from the independent uniform theorem. Only a robust mark meeting order, specificity and resolution conditions can be called a candidate.

Keep the two fits separate, do not combine p values, and report all failed gates. Freeze plan and implementation and pass fixtures before the one lock and score. No ridge sweep, fresh model calls, field inputs, external assessment or schedule changes. Stop on missing inputs, rank, clock, coverage, budget or verification failures. Independently regenerate target paths, verify original timestamps, derive axes via six between-view differences and whitening, check all measurements within 10⁻⁷ with identical decisions, and provide portable replay. Cap at 90 CPU minutes, 3 GiB additional disk. W2, C134 and all prior holds remain.
