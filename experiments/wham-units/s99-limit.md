# S99 mathematical supplement · A limit of finite recordings

31 December 2026 UTC · Derived after the registered run. This argument uses no fitted values or model outputs. Its numerical example is a bound for a hypothetical smooth process. The measured S condition used steepness 40 throughout.

**Claim.** With no bound on how fast a smooth transition may change, the sign jump in the S99 generator cannot be distinguished uniformly from all smooth alternatives by any finite-sample test. This remains true if the physical delays are observed perfectly. This is one family of counterexamples. It is not a claim that every structural hypothesis is untestable.

### Matching the two moments

Write μ for uniform probability on [−1,1]. Take a stationary chain with transition density relative to μ equal to 1 − .8 f(u)f(v). The reference step has f = s = sign. For k ≥ 40 let

```
q = ∫₀¹ (1 − tanh(ku)) du,    r = ∫₀¹ u (1 − tanh(ku)) du
A = 1 / (1 − 4q + 6r),        B = A(−6q + 12r)
f(u) = A tanh(ku) + B u.
```

The nonnegative integrand in q is decreasing, so 0 ≤ r ≤ q/2 by pairing u with 1−u. Also q = 1 − log(cosh k)/k ≤ log(2)/k < .7/k. Hence 1 ≤ A ≤ 1/(1 − 2.8/k) ≤ 100/93 and −6Aq ≤ B ≤ 0. On [0,1] the function f is concave with f(0)=0 and f(1) ≥ A(tanh k − 6q)>0. Consequently 0 ≤ f ≤ A there. Extend by oddness. Since .8(100/93)² < 1, the kernel is strictly positive. Oddness gives normalization and preserves μ.

Substitution gives A(1−q)+B/2 = 1 and A(1/2−r)+B/3 = 1/2. Thus Eμ|f| = 1 and the two population correlations match the step for every k. The conditional expectation of the next sign is −.8 f(u), a smooth function, while the step has a jump of magnitude 1.6 at zero.

### A bound for any decision rule

The same construction controls the **entire observed sequence**, beyond just the two correlations. In L¹(μ),

```
E|f − s| ≤ (A−1) + |B|/2 + A q = A(8q−12r) ≤ 8 A q.
```

Define total variation (TV) as the largest difference in probabilities of the same event under two laws. For u and v independent with distribution μ, the stationary average of the one-step conditional TV distances is

```
.4 E|f(u)f(v) − s(u)s(v)| ≤ .8 E|f − s| ≤ 6.4 A q.
```

The first inequality follows by adding and subtracting s(u)f(v) and using E|f| = E|s| = 1. Replace one transition at a time in the joint path law. At the replaced transition the current marginal is μ, since either kernel preserves μ. Keeping the same prefix and the same conditional law for the suffix cannot enlarge the averaged difference. Summing the bounds over all T transitions across independent stationary recordings gives

```
TV(paths) ≤ min(1, 4.48 T / (k − 2.8)).
```

Any common observation mechanism conditional on the paths preserves this upper bound. This includes the same random nuisance process, waveform rendering, repeated placements, frozen encoder, feature selection and decision rule. It excludes generator-specific side information such as labels, random streams or different recording devices systematically assigned to different generators.

### What the bound says at this scale

Consider 48 independent stationary paths of 30 events under one unknown mechanism. There are 48 × 29 = 1,392 transitions. At k = 1,000,000 the TV upper bound is below .006237. A test whose false jump probability under that smooth alternative is at most .05 has power to call the reference jump **below .05624**. This is a hypothetical comparison with identical observation channels, not a measured error rate or a bound for the specific k = 40 condition. The [rational calculation](s99_limit.py) verifies the arithmetic.

For any fixed finite T, increasing k makes the upper bound arbitrarily small. More events can help against a specified smooth alternative. A uniform claim needs a restriction such as a known maximum slope under the smooth hypothesis, a minimum transition width at a declared resolution, or independent evidence beyond this observation channel.
