# S102 analytical supplement · What is lost by keeping only a binary sign?

31 December 2026 UTC · Derived after the S102 protocol was frozen, without using any S102 model observations. This separate calculation changes no gate. [Exact arithmetic](s102_resolution.py) · [Synthetic laws](s99-plan.md)

Consider a fresh experiment with **one unknown law**, G or S at steepness 40, that generates 48 independent stationary paths of 30 physical delays each. The decision is whether to report a jump. A false positive means reporting G under S. The observation channel is the same in both cases. This calculation assumes neither model-specific labels nor other panels from which the answer can be inferred.

| Ideal information available | False positive probability under S | Probability of detecting G |
|---|---:|---:|
| All 1,440 true signs in order, any decision rule | ≤5% | **<40%** |
| True signs plus one flag per event for magnitude ≤125 µs, explicit rule | <3.4% | **>85%** |
| Same flag from a magnitude estimate with absolute error ≤10 µs, signs still exact | <4.6% | **>81%** |

The two lower bounds use only disjoint pairs. The upper bound allows using every transition. The observation budget concerns paths from one law, with no replication credit for placements. An anonymous binary symbol produced by a different transform of the waveform need not equal the sign. Nothing here rules out all binary codes. These are bounds for two known synthetic laws at a specified resolution.

## A sign discards the magnitude near the transition

Write x for the physical delay divided by 5 ms, uniform on [−1,1]. Under either law the transition density relative to uniform probability is

```
1 − a f(x) f(y),     a = 4/5.
```

Under G, f(x) is the sign. Under S it is A tanh(40x)+B x with the S99 moment constraints. The functions are odd. Write U=|x|, M=f(U) and R for the product of consecutive signs. The map from a sign sequence to its initial sign and all its R values is bijective. Conditional on the magnitudes its density factors into a fair initial sign and independent terms

```
P(R_i=r | U) = (1 − a r M_i M_{i+1})/2,     r=±1.
```

Summing over the signs leaves independent uniform magnitudes. In G every M equals 1. In S we have E M=1 and v=Var M between .00979 and .00980. A single sign transition has exactly the same distribution under both laws. Overlapping transitions need not be independent under S, since they share a magnitude.

## Upper bound using the complete sign path

Let L be the likelihood ratio of the sign data under S relative to G. Expand its square with two independent copies of the unobserved magnitudes. Write (m,n) for the two M values at one vertex and (u,w) for those at the next. Averaging the two likelihood-ratio factors over one independent G edge gives

```
K((m,n),(u,w)) = 1 + c (m u − 1)(n w − 1),      c = 16/9.
```

This follows by summing the two products divided by the G edge probability. In the centered basis (1,p,q,pq) with p=m−1 and q=n−1, the coefficient matrix of K and the Gram matrix of the basis are

```
B0 = [[1,0,0,c], [0,0,c,c], [0,c,0,c], [c,c,c,c]]
D  = diag(1,v,v,v²).
```

The 29-edge second moment is the upper left entry of (B0 D)^29. All entries are nonnegative, so v=.00980 gives an upper bound. As a separate check, expand the product over subsets of edges. A contiguous run of j occupied edges has weight c^j u_j², where u_0=1, u_1=0 and u_j=v(u_{j−1}+u_{j−2}). Indeed, integrating one factor m u−1 against the basis (1,u−1) gives the matrix with rows (0,v) and (1,v), which satisfies this second-order recurrence. Runs separated by a vacant edge use disjoint vertices. The script verifies agreement of both recurrences for every length up to 29.

Taking the 48th power for independent paths and subtracting one yields E_G[(L−1)²] < .504. For a jump decision with probabilities p under G and q under S, Cauchy–Schwarz applied to the centered decision under G gives

```
(p−q)² ≤ .504 p(1−p).
```

If q≤.05 and p≥.40 the ratio on the left divided by p(1−p) is at least .35²/(.4×.6) > .504. The minimum occurs at p=.40 and q=.05. This proves the first row, also for randomized decisions with independent randomization.

## One amplitude flag suffices for this comparison

Pair events (1,2), (3,4), …, (29,30) in each path. Count pairs with **equal signs and at least one magnitude no greater than b=1/40**. Report a jump if the count is at most five. This is an explicit analytical witness with known scale and origin. It was not chosen by measuring WhAM.

There are 720 independent pairs for this particular statistic. Their magnitudes are disjoint and the intervening sign increments have been marginalized out. With F(b)=∫₀ᵇ f(u) du, the per-pair probabilities and the count law are

```
G     p_G = b(2−b)/10
S     p_S = b(2−b)/2 − (2/5) F(b) [2−F(b)]
      F(b) = A log(cosh(40b))/40 + B b²/2
count ~ Binomial(720,p).
```

The exact G tail at five is approximately .85074. A rational lower bound on p_S gives an upper bound of .03367 on the S tail. If each reported magnitude is within .002 in normalized units, the observed count lies between the exact counts at thresholds .023 and .027. Use the larger threshold for the lower power bound and the smaller for the upper false-positive bound. The errors may be dependent. **The sign must remain correct.** There is no error guarantee here for estimated signs, uncalibrated feature scales or missing events.

## Arithmetic and limitations

The script uses rational intervals. For q=∫₀¹(1−tanh(40x))dx, use the positive series for log 2 at 1/3 and bound exp(−80) by 2⁻⁸⁰. For r=∫₀¹x(1−tanh(40x))dx, extend to infinity. Integrating consecutive partial sums of the alternating exponential series bounds that integral by consecutive sums of (−1)^(j−1)/(3200j²). Subtract a bound for the omitted tail. The [moment formulas](s99-limit.md) give intervals for A and B. Substituting the constraint ∫₀¹ x f(x) dx=1/2 gives

```
v = A²(1−tanh(40)/40) + B − B²/3 − 1.
```

The bounds on log cosh for the flag probabilities follow by comparing finite series for cosh and exp with a positive remainder bound. Run `python -I -B s102_resolution.py` with assertions enabled. Only final diagnostic printouts use floating point.

An actual detector would have to establish sensitivity to very small delays around a boundary without access to the generator. The ideal flag width is two native samples and the illustrative magnitude tolerance is 0.16 of a sample at 16 kHz. Neither is implied by accurate event detection. There is no universal guarantee against narrower smooth transitions, no evidence from this calculation about noise rejection, and no conclusion about sperm whales.
