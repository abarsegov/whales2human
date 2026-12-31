# Peleng · S107 · What did local frame subtraction discard?

31 December 2026 UTC · Registered retrospective supervision diagnostic · [S106](https://github.com/abarsegov/whales2human/blob/b520a1cfd0b7de0dbddcd95e3f692103934c4fac/experiments/wham-units/s106-status.md) · [S105](s105-status.md)

## Question

A difference of two individually normalized frame averages annihilates any identical additive vector in the window. Does retaining their sum improve physical delay prediction and restore sensitivity to small signed delays? Use one specified decomposition of the same frozen frames with the same automatic peaks. No new windows, detector changes, label-dependent boundaries, model calls, field data, or external tests.

S102 is training only and S99 is transfer only. Both synthetic banks and the S106 results have been seen. This is a controlled diagnostic, not independent confirmation or a unit detector. Every previous stop stands. C134 and W2 remain in force.

## Representations and transfer

For each existing WhAM peak use the original ±45 ms support. L and R are separately normalized Gaussian-weighted frame averages centered at −12 and +12 ms respectively with standard deviation 10 ms. The two raw blocks are d=R−L and s=R+L. They determine both original averages. Fine peak times need not coincide with a frame. Do not assume discrete symmetry. Reconstruct d from each raw archive and compare against its stored event array, including both frozen block 10 and the codec. Cache s. Verify raw file hashes, both sets of timestamps, grouping and frame clocks. Independently rederive the two lobes and check the cache from the frames within 10⁻⁷. Carry forward S106 timing (within 35 ms of truth, 70 ms maximum spread), eligibility, support, duplicate checks, noise veto and ordinal matching. Never parse S99 truth before the prediction lock.

Use every signal recording in each bank. There are 24 draws, two renderings per draw, four matched laws per rendering and 30 events per path. The laws share timing, carriers, background and levels. I has independent uniform signed delays from −5 to +5 ms. The other laws include one jump and two smooth dependencies. Training rows include four placements k=0,64,128,192 of the same event with equal weight. Score k=0 and k=3 separately on S99. No inference from treating copies as new trials.

Fit the supervised affine ridge of S106 in µs, using the global training mean per feature and one unpenalized intercept. Use one penalty per block, λ_b=.01 tr(X_bᵀ X_b)/dim_b with X_b centered on training rows. Minimize total squared residual plus the sum of λ_b times each squared coefficient norm. The joint model contains the previous difference-only model at zero coefficients on the added block with its original penalty. No tuning of penalties, scale, filters or directions. No calibration, sign flip or normalization on transfer.

| Arm | Inputs |
|---|---|
| H | Primary WhAM joint [d,s] |
| B | WhAM d alone, original S106 H |
| M | WhAM s alone |
| P | WhAM [d, s from a different event] |
| V | WhAM joint with deranged training labels |
| D | Codec joint [d,s] |
| E | Codec d alone, original S106 D |
| U | Original four native acoustic centroids |
| T | Original preceding interval |

P uses one derangement of 30 events per bank b, draw i and rendering r from PCG64 [261231107,b,i,r]. Apply the same derangement to s across every law and placement in that rendering on each side of transfer. This preserves input dimension and marginal scale. Cross-block dependence and effective degrees of freedom may differ. V uses the S106 training-label derangement PCG64 [261231106,i,r] with unchanged test labels. In both cases repeat permutation draws only until there are no fixed points. No target information is needed for P. Use S106 predictions only for numerical equivalence checks on B,E,U,T after lock.

## Tests fixed before extraction

Keep all [S106 endpoint definitions and thresholds](s106-plan.md) for every arm. This includes full sign, correlation, absolute errors, central sign and AUC, signed flags and cross-placement stability by rendering index and pooled, on all four laws and separately. Report the sharp-null sign and shell tests for I, using both renderings, separately by placement. Report missing ratios and fail the relevant gate. A central delay satisfies |y|≤125 µs. No exact 0 or boundary value on I is allowed for the assignment tests. A central claim requires the original composite. H and U must each meet coarse, fine, stability and assignment gates. T and V must each fail coarse, fine and assignment. No noise group may be eligible. Neither P nor M can substitute for H.

For incremental comparisons, within each of the 24 draws pool both renderings and compute mean absolute error (MAE) per placement separately on (i) all I events and (ii) true central events from all four laws. Omit draws without any central events from that comparison only and report the denominator. Require at least 20 contributing draws. Compare H to B, P and D and D to E. For each pair report median paired MAE reduction in µs, median fractional reduction (baseline minus proposed divided by baseline), wins, losses and one-sided exact sign probability excluding ties. Require positive baseline errors. Report a marginal, conservative ≥95% distribution-free interval for the median fraction with endpoints the j-th smallest and j-th largest paired fractions. Choose the largest j with twice the Binomial(n,.5) lower tail through j−1 at most .05. No pooling of placements, multiplication of probabilities or simultaneous confidence claim.

A comparison passes only if ≥75% of included draws improve, the median fraction is ≥.10 and its interval lower endpoint exceeds zero. Broad added value requires H over B and P at both placements on I. Central error improvement requires the same comparisons within the central band. A useful fine-scale increment requires those central improvements plus the full central composite. A qualified codec advantage additionally requires H over D in both bands and both placements. Report the codec's own D versus E changes even on failure. Treat higher error reduction alone as insufficient for correct small signed flags. No claim of superiority to raw acoustics or inference of discreteness.

## Audit and stop

Freeze plan and core implementation and pass analytic fixtures before a single extraction, lock and scoring run. Stop on inconsistent inputs, frame reconstruction, timing, support, numerical, verification or budget failure. Independently regenerate paths, recover calibration using a separate solver, verify predictions within 10⁻⁷ µs, and rederive all decisions and intervals. Package replay from the cached event blocks including both extraction and separate frame-check code. The large parent frame files remain in their sealed archives. Limit 120 CPU minutes and 5 GiB additional disk. No changes to schedules, access or prior holds.
