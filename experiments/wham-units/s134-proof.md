# S134 · What paired signs identify when the observation may have memory

31 December 2026 UTC · [Registered checks](s134-plan.md) · [S133 bound and transition densities](s133-proof.md) · [Empirical diagnostic](s134-status.md)

## What would suffice

Write Sₜ for a physical sign and Yₜ, Zₜ for the two reported signs. A zero report means abstention. Write Yₜ = Sₜ Aₜ and Zₜ = Sₜ Bₜ, so the correctness codes Aₜ and Bₜ belong to {−1,0,1}. Let C(k) = E[Sₜ Sₜ₊ₖ]. All moments here are raw products. Centering the reports can change the identities.

Suppose the **whole error process** is independent of the whole sign process, with constant means a and b. If the error codes have product expectation ab across views at all lags including zero, then E[Yₜ Zₜ₊ₖ] = ab C(k). For ab ≠ 0,

```text
C(k) = E[Yₜ Zₜ₊ₖ] / E[Yₜ Zₜ].
```

Mutual independence between placements and times is sufficient. Under independence over time of the paired errors, but with contemporaneous dependence, the numerator for k > 0 is still ab C(k). The denominator is instead q = E[Aₜ Bₜ]. When nonzero this scales the ratio by ab/q. If a true nonzero C(1) is supplied independently and a ≠ 0, temporal independence within a single view still gives

```text
C(k) = C(1) E[Yₜ Yₜ₊ₖ] / E[Yₜ Yₜ₊₁],     k ≥ 1.
```

These are population identities. The supplied anchor would be the correlation of the true **signs**, not the signed delays. No such anchor is presumed in blind discovery. Temporal independence of the errors alone does not imply independence from the physical signs.

For example, both sensors can report the same sign after one shared independent random flip per event. With flip probability e the two reports always agree and q = 1. Yet ab = (1−2e)². Without knowledge of e, agreement alone says nothing about the number of jointly wrong calls. This example does not by itself rule out identification from longer histories.

## An exact ambiguity at every length

A stronger construction allows causal common observation errors. The latent sharp and continuous mechanisms have **the same uniform stationary distribution, the same adjacent sign correlation −.8 and the same adjacent physical delay correlation −.6**. The joint law of their two reported sign sequences will be identical at every length. The law of the physical signs differs already at lag two.

Use ρ = 4/5. For the sharp process G, let Xₜ be the normalized delay and Sₜ its sign. Given the current sign s, the next sign is positive with probability (1−ρs)/2, regardless of earlier history. Present Sₜ to a pair of placement channels.

For the other process use the strictly positive reversible density J of [S133](s133-proof.md), with ρ < c ≤ .805, L = c²/(2(c−ρ)), and f(x) = clip(Lx,−c,c). Its conditional mean of the next sign is −f(x), a continuous function with two corners. Its true lag-two sign product exceeds ρ² by (c−ρ)(3ρ−c)/3. None of the following operations alters that chain.

Define a reported proxy V₀ = S₀. Suppose the last proxy was v and the current physical state is x. Set

```text
p = (1−f(x))/2,       q = (1−ρv)/2.
```

Observe the next physical sign, then draw a fresh independent uniform number W on [0,1]. Construct U = pW if that sign was positive and U = p + (1−p)W otherwise. Report Vₜ₊₁ = +1 if U < q and −1 otherwise. This observer reads the current sign, the previous delay and its own last report. It has no access to future events.

Conditional on the augmented past, the two branches of U have probabilities p and 1−p. Their mixture is uniform. Consequently the proxy is positive with probability q conditional on that past. Its balanced initial distribution and transition probabilities are exactly those of the sharp sign chain, which proves equality for every finite word by induction. Feeding the proxy to the **same pair of placement channels** as under G preserves equality after averaging over the proxy. One can even make both channels noiseless copies. There is no claim that the full observation mechanism from physical state to proxy is identical across the two hypotheses.

## How often does the proxy change the truth?

The positive physical and proxy signs correspond to U < p and U < q. Their conditional mismatch probability is |p−q|. For eₜ = Pr(Vₜ ≠ Sₜ), the triangle inequality gives

```text
eₜ₊₁ ≤ E|f(Xₜ)−ρSₜ|/2 + ρ eₜ.
```

Stationarity makes |Xₜ| uniform on [0,1]. The integral of min(Lx,c) is ρ, so the area below ρ on [0,ρ/L] equals the area above it on the rest of the interval. The first is a triangle of area ρ²/(2L). Hence E|f(Xₜ)−ρSₜ| = ρ²/L and

```text
eₜ ≤ ρ² (1−ρᵗ) / (2L(1−ρ)) ≤ ρ² / (2L(1−ρ)).
```

This bounds a marginal error at each event before optional placement noise. It gives no bound of the same size on the chance of at least one error in a long recording. The bound tends to zero as c decreases to ρ. For each finite L the true gap remains positive. Consequently unrestricted temporal observation errors can erase a qualitative difference even when each error is rare. This construction does not show that any prescribed gap can be hidden at arbitrarily small cost.

## Exact finite checks

The all-length claim rests on the conditional argument. [Code](s134_proxy.py) also uses a finite chain on the S133 Simpson nodes with one-sided signs at zero. Its transition probabilities are the quadrature masses times J. On each interval J is affine in the next state, so these rows sum to one and integrate the conditional sign probability exactly. Each of the three discretizations carries its own proxy update. Forward summation checks all 340 paired words of lengths one through four with independent placement flips of .1 and .2 after the proxy. A [separate implementation](s134_verify.py) sums the hidden sharp paths for each word. It also checks the error bound by the triangular area and verifies the true lag-two excess. The finite illustration is distinct from a claim to integrate every path of the continuous observer by quadrature.

## Scope

Both the common error distribution and its temporal mechanism are unknown in the counterexample. Independent raw measurements, known error restrictions, observations of the physical delays, or additional timing or feature information could separate the models. The construction concerns paired sign strings. It does not imply that all acoustic representations are indistinguishable or that WhAM implements this observer. The synthetic data diagnostic addresses one error assumption. It cannot prove a latent jump, a smooth mechanism or a discrete inventory.
