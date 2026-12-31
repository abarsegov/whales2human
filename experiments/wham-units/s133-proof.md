# S133 · A sharp gap at lag two under reversibility and a physical slope bound

31 December 2026 UTC · [Verification plan](s133-plan.md) · [Meaning for WhAM](s133-status.md)

## The claim and its scope

Let X be a stationary first-order Markov chain on [−1,1] with uniform probability μ. Suppose its transition operator P is reversible with respect to μ. Write σ(x) for its sign, with an arbitrary choice at zero. Let ρ = 4/5. Fix the sign correlation at lag one to −ρ and assume f = −Pσ has an L-Lipschitz version on this physical coordinate. There is no oddness assumption on f. Denote the lag-two sign correlation by a₂. The sharp sign process G has density 1 − ρσ(x)σ(y) relative to μ and a₂ = ρ².

For the Lipschitz class, finite L is feasible exactly when L ≥ 5/2. Define c as the unique root in (ρ,1] of c − c²/(2L) = ρ. Then

```text
a₂ − ρ²  ≥  c² − 2c³/(3L) − ρ²  =  (c−ρ)(3ρ−c)/3  >  0.
```

Equality holds for a continuous symmetric transition density. It is a sharp bound for Lipschitz conditional means. The exhibited extremizer has corners, so no assertion of attainment in the infinitely differentiable subclass is intended.

## Lower bound

Use the inner product with respect to μ. Reversibility and the Markov property give a₂ = ⟨σ,P²σ⟩ = ‖Pσ‖². Also ⟨σ,f⟩ = ρ and ‖σ‖² = 1. Thus a₂ − ρ² = ‖f − ρσ‖².

Replace f by its odd part g(x) = (f(x)−f(−x))/2. This leaves the constraint and the Lipschitz bound intact and can only decrease the squared norm, by orthogonality. For 0 ≤ x ≤ 1, g(x) ≤ min(Lx,1), since g(0) = 0 and conditional means of signs are bounded by one. The integral of g on [0,1] must be ρ. The integral of this upper envelope is L/2 for L ≤ 1, and 1 − 1/(2L) otherwise. This proves necessity of the slope threshold.

For feasible L, the function c ↦ c − c²/(2L) is strictly increasing for ρ ≤ c ≤ 1 and crosses ρ. Put h(x) = min(Lx,c) on the positive half and extend it oddly. Its integral on the positive half is ρ. The difference of squared norms satisfies

```text
∫₀¹ (g² − h²) dx = ∫₀¹ (g−h)² dx + 2∫₀¹ (h−c)(g−h) dx ≥ 0.
```

On the ramp both factors in the last integrand are nonpositive. Elsewhere the first factor vanishes. Integration of h² gives c² − 2c³/(3L). The even part of f cannot improve the answer. This lower bound holds before imposing the remaining requirements on a Markov transition.

## An attaining Markov transition

Set f = h, u(x) = |f(x)| and use the symmetric density

```text
K(x,y) = 1 + (u(x)−ρ)(u(y)−ρ)/(ρ(1−ρ)) − f(x)f(y)/ρ.
```

Its rows integrate to one because ∫u dμ = ρ and ∫f dμ = 0. Hence μ is stationary. The even term is orthogonal to σ and ∫fσ dμ = ρ, so Kσ = −f. When the two signs are equal the density is (1−u(x))(1−u(y))/(1−ρ). When they differ, add 2u(x)u(y)/ρ. These formulas prove nonnegativity, including at c = 1 where zeros are allowed. The expression is continuous even at zero. This proves feasibility and sharpness.

## Matching the physical correlation as well

For ρ < c ≤ 161/200, the minimum is unchanged if the adjacent correlation of the actual signed delays must also equal −3/5, as under G. Here μ has variance 1/3. Use the same f and set

```text
w = c/L,     m = ∫ x f(x) dμ = c/2 − cw²/6 = c/2 − 2(c−ρ)²/(3c),
r(x) = x − f(x)/(2ρ),      d = ∫ x r(x) dμ = 1/3 − m/(2ρ),
λ = (m²/ρ − ρ/4) / d²,
J(x,y) = 1 − f(x)f(y)/ρ + λ r(x)r(y).
```

The function r is odd and orthogonal to σ because ∫xσ dμ = 1/2. Thus the rows integrate to one, J is symmetric and Jσ = −f. Direct integration gives E[X₀X₁] = −m²/ρ + λd² = −ρ/4. Multiplication by three gives the required correlation.

For completeness, 2/5 < m ≤ 161/400 follows by the displayed formula and 0 < c−ρ ≤ 1/200. Consequently d ≥ 1/3 − (161/400)/(2ρ) > 0. Using this lower bound in the denominator and m ≤ 161/400 in the numerator gives 0 < λ < 2/5. On [0,1], r is linear in each of [0,w] and [w,1]. Its extreme values occur at zero, w or one. At one it lies between zero and 1/2. At w it is w − c/(2ρ) ≥ −1/2, since w = 2(c−ρ)/c ≥ (c−ρ)/(2ρ), and w ≤ 1/80. Oddness gives ‖r‖∞ ≤ 1/2. Therefore

```text
J ≥ 1 − (161/200)²/ρ − (2/5)/4 = 2879/32000 > 0.
```

This construction proves the stronger case only in the stated range. The base K need not match that additional correlation.

## What an observation can change

Suppose G generates the true signs. At each position independently flip the observed sign with probability e, independently of the chain. Put b = (1−2e)². The observed correlations are −bρ and bρ² at lags one and two. Their difference after squaring the first is ρ² b(1−b), strictly positive for 0 < e < 1/2. Positive excess by itself is therefore compatible with a sharp underlying law. The example also changes the observed first correlation. It does not assert equality of both observed moments with the fixed-ρ alternatives.

Without a physical upper bound on L, c tends to ρ as L grows, so the guaranteed gap tends to zero. Without reversibility the squared norm identity can fail, as in [S129](s129-proof.md). If the observed state omits memory, P² may fail to describe its lag-two transition. Contextual embeddings can depend on both neighboring events and recording conditions. Their signs have no assumed independent-flip model. The proof makes no inference from WhAM scores to true signs.

## Exact checks

[Closed forms](s133_score.py) and [independent integration](s133_verify.py) use rational arithmetic. The latter splits at −w, zero and w. Simpson integration uses one-sided signs at a shared zero. Each density is bilinear inside a rectangle, so corner checks suffice for positivity. Products of two transitions in three positions have degree at most two in each variable, within the quadrature rule's exact degree of three. This verifies concrete examples separately from the proof for the whole class.
