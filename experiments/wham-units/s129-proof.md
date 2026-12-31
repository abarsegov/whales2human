# S129 · An exact smooth alternative at every fixed finite resolution

31 December 2026 UTC · [Scope and checks](s129-plan.md) · [Background](s99-limit.md)

**Claim.** Fix a finite collection of absolute-delay grids, all with known endpoints. Observe each sign and all of its range codes. There exists a stationary Markov chain with an everywhere positive, infinitely differentiable transition density which gives these observations exactly the same law as G, for any length of recording. One chain can match the whole chosen family of grids at once. It need not work for other grids. It is nonreversible.

Let μ be uniform probability on [−1,1], σ(x) the sign and ρ = 4/5. Transitions below are densities relative to μ. Start both chains from μ.

```
G(x,y) = 1 − ρ σ(x) σ(y)
K(x,y) = 1 − ρ g(x) h(y)
```

It suffices that g and h are odd with absolute values at most 1.07 and, for every signed cell C of the common refinement, their uniform conditional moments satisfy

```
E[g | C] = E[h | C] = sign(C),      E[gh | C] = 1.
```

The convention at zero is immaterial. Oddness makes every row and column integrate to one. Positivity follows from 1 − ρ × 1.07² > 0.

## Why the entire observed path agrees

For a word of cells, divide its probability by the product of their μ masses. What remains is the integral of the product of all edge densities with respect to independent uniform draws within the specified cells. Expand the product by subsets of edges. Each vertex contributes one of four factors, depending on which incident edges were selected.

| Selected edges at vertex | Integrand | Cell average |
|---|---|---|
| Neither | 1 | 1 |
| Incoming only | h | sign(C) |
| Outgoing only | g | sign(C) |
| Both | gh | 1 |

Every term agrees with G, including the two endpoints. This establishes equality of all finite observed paths, hence of the observed process, and of any common randomized observation channel applied solely to those paths. In particular no test of those observations can report G more often under G than under this smooth K. This statement includes arbitrary pooling of independent stationary recordings.

## Constructing the two profiles

Let b be the smallest positive endpoint in the common refinement, including the outer endpoint 1. On the positive half, both profiles equal 1 above b. Inside [0,b], write t = x/b, δ = 1/4096 and w = 1/12. Define the even smooth bump

```
φ(z) = exp(1 − 1/(1 − z²))  for |z| < 1, and 0 otherwise.
I = ∫₋₁¹ φ(z) dz,   J = ∫₋₁¹ φ(z)² dz.
s(t) = ∫₀^{min(t/δ,1)} φ(z) dz / (I/2).
```

The ramp s rises from zero to one. Its odd extension is smooth at zero because φ is even. All derivatives of the bump vanish at its support endpoints. Use the deficit u = 1 − s and write U = ∫u, V = ∫tu, L = ∫u², where unmarked integrals are over t in [0,1]. In particular 0 < U ≤ δ, 0 < V ≤ δU and 0 < L ≤ δ.

Use five translates φᵢ(t) = φ((t − i/6)/w), i from 1 to 5. They have disjoint interiors, entirely outside the deficit, each with integral wI, first moment (i/6)wI and squared integral wJ. Construct a common correction c and a difference d.

```
c₁ = (2U − 6V)/(wI),      c₂ = (6V − U)/(wI)
c = c₁ φ₁ + c₂ φ₂
A² = (L + ∫c²)/(6wJ),     A > 0
d = A (φ₃ − 2φ₄ + φ₅)
g(x) = s(t) + c(t) + d(t)
h(x) = s(t) + c(t) − d(t)
```

Extend g and h by oddness. The join to the constant part is smooth. The two corrections satisfy

```
∫c = U,     ∫tc = V,      ∫d = ∫td = 0,
∫d² = L + ∫c²,           ∫c² = wJ(c₁² + c₂²).
```

Thus g and h each average to 1 on the first positive cell. Further,

```
∫[(s+c)² − d²] = 1 − 2U + L + 2U + ∫c² − ∫d² = 1.
```

This is the required mixed moment. Both weighted averages ∫t g(bt) dt and ∫t h(bt) dt equal 1/2. Outside the modified range both profiles are constant on each side. Oddness now supplies all the negative cells and Eμ[xg(x)] = Eμ[xh(x)] = 1/2. Consequently the adjacent sign correlation is −ρ and the adjacent signed-delay correlation is −3ρ/4, using Varμ(x) = 1/3. Both agree with G.

### Size and positivity

On [−1/2,1/2] the bump is at least exp(−1/3), so I > .7 and J > .5. Also J ≤ 2. We have |c₁| ≤ 2δ/(.7w), |c₂| ≤ δ/(.7w) and

```
∫c² ≤ 10δ²/(.49w)
2A ≤ 2 sqrt((δ + 10δ²/(.49w))/(3w)) < .07.
```

The ramp lies in [0,1]. Everywhere a correction is active the ramp equals one and at most one bump is nonzero. Each correction has absolute value below .07. Therefore both profiles are nonnegative on the positive half and uniformly bounded in absolute value by 1.07 over the entire domain.

## How the equivalence can break

* **Resolve the ramp.** Given a positive magnitude r, the sign-switch probability is (1 + ρ g(r))/2 after averaging the next magnitude. On 0 < r < bδ, g(r) = s(r/b) has mean strictly below 1. G switches with probability .9 there. An added cut at bδ resolves a difference. The original quantifier was one construction per finite family. Another construction could hide in a finer grid.
* **Observe direction in the exact state.** At x = b/2 and y = b, the two kernel values K(x,y) and K(y,x) differ in absolute value by 2ρA. This violates detailed balance for the uniform stationary distribution. The binned observations themselves remain reversible.
* **Require reversibility.** For a stationary reversible Markov chain on this state space, the transition operator P is self-adjoint on L²(μ). To match G, the first two sign correlations must be −ρ and ρ². Since the sign has unit norm, the second is ⟨σ,P²σ⟩ = ‖Pσ‖². It follows that ‖Pσ + ρσ‖² = 0. A jointly continuous transition density on the compact square makes Pσ continuous, so it cannot agree almost everywhere with the discontinuous −ρσ. Thus exact equality is impossible under these added assumptions. For the specific reversible kernel obtained by replacing h with g, the excess lag-two sign correlation equals ρ²(Eμ[g²] − 1) > 0.

## Interpretation

The jump in G refers to the conditional distribution of the next signed delay. The smooth process lives on the same continuous physical coordinate. It can vary sharply inside the smallest cell and uses compensating deviations. No physical plausibility or bound on derivatives is assumed. This exact example differs from the reversible smooth law in S128. It leaves that comparison intact.

The proof does not apply automatically to recordings, raw embeddings, clocks or a paired path revealing extra within-cell information. It does apply to a downstream procedure that receives only these codes and common nuisance independent of residual within-cell variation. Discovering structure in unsegmented acoustics requires a separate observation model and independent validation. No unit claim follows.
