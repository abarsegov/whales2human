# Peleng · S129 · Can a smooth process exactly match every sequence of binned delays?

31 December 2026 UTC · [S128](https://github.com/abarsegov/whales2human/blob/52811a63c73072290bd4d12509f42233984f59cb/experiments/wham-units/s128-status.md) · [Finite-sample limit](s99-limit.md) · [Sign resolution](s102-resolution.md)

A mathematical follow-up to S128. The proposed construction was derived after seeing that study. It does not fit or evaluate a new WhAM projection. The aim is to decide what the successful physical reference could establish with indefinitely many stationary observations. The earlier finite-sample approximation in S99 does not answer exact equality at a fixed partition.

## Claim and exclusions to check

Compare the sharp reference G with a new smooth stationary Markov chain on normalized signed delays in [−1,1]. Require identical uniform stationary marginals, the same adjacent signed-delay and sign correlations, a strictly positive smooth density, and equality of all finite observed sequence probabilities under sign plus any fixed finite family of magnitude grids. Construct one alternative *per family*, with the first positive endpoint of the common refinement denoted by b. The alternative is allowed to violate detailed balance and to change arbitrarily quickly. Prove separately what fails if the alternative is reversible.

The observation may include independent nuisance and processing conditioned solely on the recorded sequence of cells. No raw side information, independently informative companion sharing exact magnitudes, estimated cuts from hidden delays, or claim about all embeddings. Test a newly supplied subinterval that resolves the construction and a reversible perturbation as separation checks.

## Fixed verification

The [derivation](s129-proof.md) defines the profiles and integral identities. Freeze it, this plan and both numerical scripts before computing any numerical endpoints. Evaluate the union of the two S128 grids, with b = 1/40, local transition width δ = 1/4096 of b and bump radius 1/12 of b. Use adaptive quadrature for the main calculation. Independently reconstruct with fixed 192-point Gauss–Legendre integration on each support, solve the moment equations and expand edge subsets. Neither method samples random paths.

* Check the normalization, two correction moments, squared correction balance, strict bounds and smooth profile symmetries. Check conditional averages of g, h and gh, the marginal first moments against x and both lag correlations.
* Keep the positive and negative first cells. Combine the remaining cells of either sign for computation since the profiles there are exactly constant. Compare conditional density factors for all words of lengths 1 through 6 in this four-letter alphabet (5,460 words). Use the recurrence for one implementation and independent subset expansion for the other. Record the largest discrepancy from the sharp law. The proof covers all lengths and the unmerged grid.
* For signs alone, replacing h by g must break lag-two equality in the predicted direction. Conditioning on the absolute delay below bδ must change the probability of switching sign. Require a positive separation above 10⁻⁹ for each of these control differences. Report an explicit witness against reversibility. Check positivity using a uniform analytic lower bound.
* Require agreement on all discrete checks and absolute numerical error at most 10⁻⁹ for identities and cross-method quantities. Stop on any violation and do not use numerical agreement as a substitute for the proof. No tuning. One calculation, one audit and one clean replay, 15 CPU minutes and 16 MiB retained.

This is a scope test for a synthetic reference. No new field inputs, model calls, assessments or changes to W2, C134, W v1.0 or any later stop.
