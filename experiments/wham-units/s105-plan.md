# Peleng · S105 · How much can 30 perfect delays tell us?

31 December 2026 UTC · Synthetic simple hypotheses · [S104 stop](https://github.com/abarsegov/whales2human/blob/a3cc12c8455a7095ce8b44ff4cb97853f5fe5f4b/experiments/wham-units/s104-status.md) · [Earlier sign bound](s102-resolution.md) · [Smooth-family limit](s99-limit.md)

**Question.** S104's order statistic confused a smooth process with a jump even on true delays. Determine the best attainable discrimination for these two specified processes when the analyst knows both transition laws. Separate information in one path from the gain of replication, and loss of the magnitude from loss of its sign close to zero. This planning document precedes all new simulation. Earlier synthetic results motivated the choices. No changes to previous stops, no new WhAM inference, field data, hidden tests or schedules.

## Fixed population and observations

One recording contains 30 ordered events. Initial x is uniform on [−1,1], with physical signed delay 5x ms. Every following x has transition density relative to uniform probability

```
K(x,y) = 1 − 0.8 f(x) f(y).
G    f(x) = sign(x)
S    f(x) = A tanh(40x) + Bx
```

Choose A,B so that the integrals on [0,1] of f and xf equal 1 and 1/2, respectively. Check positivity and moments. Both laws have the same marginal delay and adjacent sign and amplitude correlations. They are proxies for a jump versus a smooth change in dependence. Neither establishes a biological unit.

Use exactly five deterministic channels. No tuning of the origin, width, threshold or steepness.

| ID | Observation per event |
|---|---|
| E | Exact signed physical delay |
| R | Signed delay rounded to the nearest 62.5 µs, including a bin about zero and half bins at both endpoints |
| F | True sign and one bit for absolute delay ≤125 µs |
| Z | Same central flag, with the sign erased inside it |
| B | True sign alone |

R is an illustrative scalar quantizer at one 16 kHz sample. It is not a model for the information available in a sampled waveform. F and Z differ only by knowledge of the central sign. All channels assume perfect segmentation, correct ordering, known zero and scale and no missing events. Magnitudes alone have identical laws by construction.

## Likelihoods

Generate iid uniform magnitudes. Independently given magnitudes, choose each successive sign product r with probability (1−.8 r f(u)f(v))/2 for neighboring magnitudes u,v. Start at an independent fair sign. All observations come from these same paths. Generate G and S independently. Reset each path at the stationary distribution.

Use L = log p(G observations) − log p(S observations), with the same observation function under both hypotheses. For E use transition products. For every bin let m and q be uniform within-bin averages of f and f². Starting with posterior moment h=0, add log(1−.8mh) and update h=(m−.8qh)/(1−.8mh) using the old h. Uniform bin masses cancel. G uses its own moments, including q=1 in the zero bin. Do not multiply marginal transition probabilities for coarsened data. Sum L across independent paths drawn from the same unknown law. No path concatenation.

## Decisions and uncertainty

For each channel and group of 1, 4, 16 or 48 independent paths from one law estimate all three quantities.

1. Best single-group accuracy with equal prior probabilities. Estimate the mixture expectation of logistic(|L|) by averaging the two classes equally within each replicate.
2. Best paired assignment accuracy when given two groups in random order with exactly one G and one S. Estimate the expectation of logistic(|L_G−L_S|) from independent G,S pairs. For one path per group also map the paired accuracy interval to the binomial probability of ≥18 correct assignments in 24 independent pairs, with random tie breaking and separate decisions. No cross-pair matching. This is an idealized reference for earlier order checks.
3. Maximum probability of reporting G under G at probability ≤.05 under S, allowing randomized ties. Enclose it by distribution-free uniform empirical CDF bands. At empirical S tail .05 minus the band width use the corresponding strict upper-tail cutoff and count G strictly above it for a lower bound. At .05 plus the width use the inclusive tail at the boundary for an upper bound. Widen G cutoffs outward by twice the numerical margin and add or subtract the band width from measured G rates. This brackets the optimal likelihood-ratio rule without assuming a continuous observation law.

Use 65,536 independent paired replicates, CPU float64, PCG64 seeded by [261231105, class index, batch index] with G=0 and S=1, 512 replicates per batch, nested groups within replicate. No resampling, optional stopping, extensions or changes after viewing results. Both classes have separate streams. Use the same draws across channels and group sizes without treating them as independent.

Give simultaneous 99% Monte Carlo intervals by splitting .01 over 100 bounds. Use two-sided Hoeffding for each posterior expectation and Dvoretzky–Kiefer–Wolfowitz bands for each class CDF with common radius sqrt(log(20000)/(2N)). Allow 10⁻⁷ absolute numerical slack per grouped log ratio and on the reported accuracy bands. Treat PRNG draws as independent and floating point as a numerical approximation. Clip probability bounds to [0,1] or [1/2,1] for optimal equal-prior accuracies. No inference from rounding. The 80% target applies separately to each criterion. Classify achievable if the lower limit is ≥.80, excluded if the upper is <.80 and unresolved otherwise. Report every cell, including overlapping bands. E alone gives an upper benchmark for any observation derived through a mechanism-independent channel from these paths. Comparisons with R, F, Z and B require the corresponding observation restriction.

## Verification and stop

Freeze implementation and pass deterministic fixtures before the one simulated run. Verify positivity, quadrature, total probabilities, matched sign pairs and different sign triples, reversal symmetry, bin boundaries, paired decisions, and strict versus inclusive ties. For each of five channels and both laws, use disjoint pairs from the one-path group of the same law as null comparisons. With half credit for ties, each of the ten results must contain .5 within the same Hoeffding allocation at N/2. Total allocation is 40 posterior means, 40 CDF bands and 10 null checks. Stop on null failure without reseeding.

Independently verify using a second integration and likelihood method, regenerate a fixed subset of paths from the saved seeds, compare grouped log ratios within 10⁻⁷, and reconstruct all summary and decision cells from saved grouped scores. Check evidence ordering where deterministic coarsening applies, allowing uncertainty. Replay the frozen simulation from a clean extracted archive. Stop on any integrity, numerical, null, replay or budget failure. Maximum 90 CPU minutes and 1 GiB additional storage. Only synthetic numbers enter. This tests a specific steepness and cannot exclude arbitrarily steep smooth alternatives. C134, W2 and all earlier holds remain.
