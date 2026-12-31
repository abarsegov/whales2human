# Peleng · S143 · Does the full ordering of other events change reproducibly?

31 December 2026 UTC · [S142 neighborhood test](https://github.com/abarsegov/whales2human/blob/f69f6c32df68369ff52c36e257ec82b5314bd3f8/experiments/wham-units/s142-status.md) · [S135 renderings](s135-plan.md) · [S136 learned retrieval](s136-status.md)

## Question

S142 found weak local overlap on new acoustic realizations and much larger overlap between *different* paths sharing acoustic settings. Use all 29 other events for each automatic peak. When one continuous delay path is replaced by another under shared rendering settings, does the change in relative distance ranks recur after re-rendering? This is a synthetic paired diagnostic. A continuous signal could give a strong result. The prior three-neighbor failure stands independently.

Use only the locked S142 distances from the inspected S131 (A) and S135 (F) synthetic event banks. Check the pinned S142 measurements against the original automatic vectors and detector tables before scoring. Keep all 12 evaluation draws 12–23, two slots each, all 30 events, both placements (0 and 30 ms), B and I. B balances ten signed intervals and I uses uniform signed delays. Each rendering uses the same nuisance streams across panels. Within a panel A and F share the full delay path with fresh timing, phase, levels, background and remote packets. Neither model inference nor additional data, physical labels, assignment files, event selection, learned alignment, neighborhood size or search is allowed.

## Fixed measurement

Use exactly H (frozen WhAM hook 9), D (codec), U (native acoustic bands), T (automatic WhAM time separation), C (frame phase separation) and Q (ordinal separation) in the [S142 protocol](s142-plan.md). H, D and U use fixed block scales from draws 0–11. Use existing integer distances, including their rounding. Omit self. Rank every other event within each row from nearest to farthest with midranks 1 to 29. Put X = 2 × rank − 30 and fill the diagonal with zeros. Each row sums to zero. A complete untied matrix has squared norm L = 30 × 29 × (29² − 1) / 3 = 243,600. Use this fixed scale even with ties. Report tied rows and energy.

Compare three versions for every method.

1. Raw X.
2. Primary X adjusted for additive sender and receiver effects on off-diagonal cells. With h the column sums of X, subtract (hᵢ + 29 hⱼ)/840 at (i,j). Check zero row and column sums. This removes preference for a few receiving events.
3. Time control. On each graph independently project X onto the orthogonal complement of all sender, receiver and absolute ordinal separation indicators and the two rank matrices T and C of the same recording, panel and placement. Use off-diagonal rows only. No paired target enters this projection. It removes a specified additive span, not arbitrary timing effects. Use a relative singular value cutoff of 10⁻¹¹ for dependent columns and verify with a second solver. T, C and Q must vanish to within 10⁻⁷. Keep U projected against the same WhAM timing controls.

## Primary comparison

For each rendering, slot and placement form the signed change Y = X_B − X_I separately for every version. Use the corresponding event ordinals, without fitted matching. The score between two recordings is the inner product of their Y matrices divided by 2L. This signed score has a fixed reference scale. It is not a probability or a sample correlation. Also report all four ordinary panel pairs B–B, B–I, I–B, I–I using inner products divided by L. Verify the change score equals half the two same-panel scores minus half the two cross-panel scores for every recording pair. An additive term common to both panels in rank space cancels. A difference can still carry changes in detector times, context or nuisance interactions. Replacing the full path cannot isolate the cause to one pulse.

Compute 12 × 12 matrices for A vs F at all four placement pairs and for A0 vs A30 and F0 vs F30. Average over the same two recording slots. For A vs F average the four placement matrices with equal weight. Report matched diagonal mean, unrelated mean across 132 off-diagonal pairs and their difference Δ. Show each draw's diagonal minus the mean of its 11 alternatives on Y and all individual placement contrasts. Include ordinary panel results within each rendering. These can share a waveform or settings. Use exact integer numerators for raw and additive-adjusted scores. Time controls use floating point and require independent agreement to 10⁻⁸.

Conditional on the fixed input design and scales, test the positive direction of the primary adjusted Y contrast by permuting the whole F draw assignment. Use the same 65,535 successive PCG64 [261231143,1] permutations of 0–11 plus identity everywhere. Preserve both slots, panels, placements and events. Count totals at least as large as observed using integer sums. Report the same reference counts for raw and adjusted scores for all methods and panel pairs as diagnostics. This null requires exchangeability under re-pairing. It is not a test of a specific timing mechanism. No pulse-level inference. Previous inspection makes this development evidence.

## Decision and safeguards

The sole primary endpoint is H adjusted Y. Require Δ ≥ 0.02 and p ≤ 0.025, positive raw Y Δ, strictly positive adjusted Y Δ at each A–F placement combination, positive adjusted B–B and I–I contrasts, adjusted Y Δ at least 0.01 above the largest of zero and the adjusted T and C changes, and H time-controlled Y Δ ≥ 0.01. U must reach adjusted Y Δ ≥ 0.05 and p ≤ 0.025, otherwise classify as inconclusive. Q must have Y identically zero and all its draw contrasts zero to numerical tolerance. No alternate gate or post-hoc change of scale. These are development margins for a new endpoint, unrelated to a calibrated biological effect size.

Freeze code before ranking the archives. Verify copied, reversed, permuted, tied and affine-transformed distances, additive effects, timing removal, independent re-pairing, changes of sign, exact panel identity and threshold ties on artificial cases. Lock ranks and time controls before comparing recordings. Independently verify the ranks exactly, the two projections, every matrix, all summaries, permutation totals and decisions. Require exact integers and flags, numerical differences ≤10⁻⁸ unless otherwise specified. Stop and record a failed guard before repairs.

Budget one S142 measurement audit, one extraction, one rank audit, one score, independent score verification and one compact replay. Limits 90 CPU minutes and 3 GiB retained. W v1.0, W2, C134, S138 and earlier holds and duplicate limitations remain, as do the S139 and S142 failures. No external evaluation, fields or animal interpretation. Field claims require independent closed verification through the coordinator.
