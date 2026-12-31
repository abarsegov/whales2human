# Peleng · S134 · Can two placements calibrate their own sign errors?

31 December 2026 UTC · [Physical signs and lag two](s133-proof.md) · [S131 frozen measurements](s131-status.md) · [Older sign calibration](s125-plan.md) · [Earlier conflicts](s126-status.md)

Two placements of one recording may share the same wrong sign. Test an implication of an independent error model on existing synthetic responses. Also ask whether a small common error with memory could hide the gap in S133. This is a retrospective development diagnostic with known signs. S131 outcomes were previously inspected. There is no new test panel or search over projections.

## Paired observations

Use only the pinned S131 compact inputs, including original generator assignments and locked rank numerators. Require the earlier S131 independent scalar audit, eligibility, timing, noise and support checks. Use every event in both pulse panels I and B, 24 independent draws per panel, two recordings of 30 events per draw. No alignment search. Keep the same event index at 0 and 30 ms. N has no signs and is only an integrity control. Require the two S125 calibration halves to agree on orientation, H2 +1 and four-band U −1. Use the full matched H2 (rank array row 1) and U (row 2). Never choose the more confident placement.

Let S be the true sign, Y and Z the oriented rank signs and A = SY, B′ = SZ. Zero remains zero and counts as unavailable. Report a complete 3 × 3 table of the two correctness codes for each method and panel, including all events. Report agreements, jointly wrong calls and their fraction among nonzero agreements, conflicts and missing events. Also report marginal means, their product, the actual joint moment and their difference. If either marginal vanishes leave the attenuation ratio undefined. Report the factor E[A]E[B′]/E[AB′] only for a nonzero denominator. This is hypothetical scaling under additional temporal assumptions. No deconvolution will be applied.

## Registered randomization

Use three alignments for each of H2 and U.

* I and B keep the original order, first recording followed by second.
* M uses B and reorders each recording by sign (negative first), absolute interval, then original time index within the cell. The intervals in ms are (0,.125], (.125,.25], (.25,1], (1,3], (3,5]. Require three events in every signed interval. This aligns known coarse physical classes across different draws. It cannot remove all acoustic differences or condition on exact magnitudes.

For each alignment let Wᵢⱼ be the dot product of the 60 A codes from draw i with the 60 B′ codes from draw j. Use the paired statistic Q = tr(W)/(24 × 60). The center under uniform draw permutations is Q₀ = sum(W)/(24² × 60). Report Q − Q₀ and the corresponding contrasts within draws 0–11 and 12–23 using their own centers. Keep draw contributions and centers. The null for each alignment is invariance under permuting the 24 second-placement vectors independently of the first. This tests alignment of errors including systematic dependencies on the signals. It is stronger than a single covariance restriction. It does not assume independent events or identify a cause.

Use the same 32,767 independent uniform permutations for all six tests. NumPy PCG64 seeded with 261231134, one call per permutation in order, permuting arange(24). Compute two-sided absolute deviation from Q₀ with ties included and the observed identity added once. Use exact integers throughout counting. Family threshold .05/6. A significant result flags nonexchangeability for that comparison. Call excess shared across halves only if significant and both half contrasts strictly positive. Never accept independence based on failure to reject. For H2 an original-order rejection blocks the proposed exchangeable error model on that panel. M is a separate diagnostic. U is a reference, never a replacement for H2.

## Mathematical question and controls

Derive the raw moment formulas when multiplicative errors are independent of all physical signs and independent between placements and times. State what remains identifiable if the true adjacent sign correlation is supplied and errors are independent over time only. Give a failure case for perfect agreement with common errors.

Check the proposed causal coupling derived before registration. Use the three strengthened reversible Lipschitz kernels of S133, the same adjacent physical and sign correlations as G. In the continuous model a common randomized observer uses the current sign, the preceding delay and its last reported sign. Couple Bernoulli probabilities p = (1−f(x))/2 and q = (1−.8 z)/2 by one uniform variate, conditional on the realized sign. Prove or withdraw equality of the complete paired sign laws with the sharp process and the per-event error bound .8²/(2L(1−.8)). The observation mechanisms may differ and have memory. No such mechanism is assumed for WhAM.

Run the S133 exact verification. Check both proxy signs at the endpoints, zero, saturation and ±.8/L, integrate the bound exactly and independently check the positive excess in S133. As a finite illustration, verify the law of every paired word through length four for independent placement flips .1 and .2 after the proxy. Use exact arithmetic. Include zero, perfect agreement with common errors, a constant permutation statistic, aligned and anticorrelated vectors, and deliberate pairing failure controls.

## Budget and stop

Freeze plan and code before any S134 measurements. One calculation and one independent implementation, plus one compact replay. Require identical contingency counts, all permutation scores, choices, fractions and verification outcomes. Require input and code hashes. Stop on a failed check and record it before repairs. 20 CPU minutes and 128 MiB retained. No model calls, field recordings, external evaluations, fitted parameters or changes to W v1.0, W2, C134 and previous stops. Neither proxy equality nor a permutation result demonstrates discrete units.
