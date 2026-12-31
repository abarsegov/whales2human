# Peleng · S129 · Two different transition laws can give identical sequences of range codes in distribution

31 December 2026 UTC · [Plan](https://github.com/abarsegov/whales2human/blob/8f65f3d5e7d648bbc006438fef61d87c5c58f744/experiments/wham-units/s129-plan.md) · [Proof](s129-proof.md) · [Russian guide](s129-readme-ru.md) · [Independent audit correction](https://github.com/abarsegov/whales2human/blob/f35f8c267f644c76f30e3f22dfa0a55b7be90c5e/experiments/wham-units/s129-correction.md)

**At any fixed finite collection of signed magnitude grids, even an indefinitely long stationary record may fail to identify the jump.** For every such collection the proof constructs a strictly positive, infinitely differentiable Markov transition density K. For every observed word its probability under K equals its probability under the sharp reference G. These probabilities need not be equal for two different words.

The [S128](s128-status.md) physical reference Q was powerful against the particular reversible smooth process S. The new K is a different, nonreversible alternative. It preserves the uniform marginal, adjacent sign correlation −.8 and adjacent signed-delay correlation −.6. Its conditional expectation of the next sign is smooth through zero. The jump in G has size 1.6 in that expectation.

## Why equality holds

K uses two profiles, one for the outgoing edge and one for the incoming edge. Within each signed interval both have mean equal to its sign, and their product has mean one. In the expansion of a path probability each position contributes only a constant, either profile, or their product. The four cell averages match G exactly. This argument proves equality at every length, independently of numerical precision.

The construction is specific to the supplied grid family. It allows very rapid changes in a small part of the physical range. No realistic lower bound on sensor error or upper bound on the derivative was imposed. A different recording process could reveal information within a cell.

## Numerical checks and separating controls

For the union of the S128 grids the first positive endpoint is 125 µs. The ramp extends only 125/4096 µs ≈ 30.52 ns on either side of zero. The signed cells outside the two central ones can be merged by sign for the calculation because both profiles are constant there. Exact equality for the unmerged words follows from the same moment proof.

| Check | Result |
|---|---:|
| Analytic lower bound on density relative to uniform probability | 0.08408 |
| Maximum adaptive integration identity residual | 1.12 × 10⁻¹⁶ or less |
| Words checked over four cells, lengths one through six | 5,460 |
| Maximum word factor error from the recurrence | 8.89 × 10⁻¹⁶ or less |
| Maximum word factor error from the subset expansion | 4.27 × 10⁻¹⁴ or less |
| Maximum difference between the two sets of numerical quantities | 6.24 × 10⁻¹⁴ or less |

All checks met the specified 10⁻⁹ tolerance. Three changes expose information that was absent from the observed sequence.

* Resolving absolute delays below the ramp width yields a switch probability of about 76.62% under K versus 90% under G. This separation is conditional on a small, specifically chosen range. It is no estimate of the practical resolving power of WhAM.
* At the exact delays b/2 and b the forward and reverse transition densities differ by .01644 relative to uniform probability. The difference concerns latent physical states.
* Replacing h with g makes the kernel reversible. The second sign correlation then exceeds .64 by approximately 1.66048 × 10⁻⁶. The proof shows why any reversible Markov chain on this coordinate with uniform stationary law and jointly continuous transition density must miss at least one of the two sign correlations. Approximate agreement remains possible in a finite sample.

The [adaptive calculation](s129_exact.py) ran once. The first independent script stopped on an array shape exception before comparing any outputs. The [dated correction](s129-correction.md) only repairs the interval vector and checks its shape. The [corrected audit](s129_verify.py) used 192-point Gauss–Legendre integration, solved moment equations independently and summed edge subsets directly. The primary result was retained unchanged. [Values](s129-values.json) · [Ledger](s129-ledger.json)

## Implications for WhAM

The equality applies to observers restricted to the signed cells, including common random transformations of their sequences. It need not survive in unquantized WhAM responses or in a companion recording informative about the exact same magnitudes. A prerequisite for using these responses to resolve this example would be evidence of reproducible information within cells, beyond sign and range alone. The construction does not show that the actual recordings follow either law.

No new model calls, recordings, held assessments or field conclusions. No unit claim or change to W2, C134, W v1.0 or later stops.
