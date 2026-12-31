# S110 · What the distance certifies

31 December 2026 UTC · [Design](s110-plan.md) · [Calculation](s110_score.py) · [Independent audit](s110_verify.py)

## Nearest continuous response for one split

Let x be the sorted nominal positions. For a proposed split the ideal response s has entries −1 to the left and +1 to the right. Write L and R for these two nonempty index sets. A comparator has values in [−1,1] and Lipschitz constant at most 1/w. Each actual position can deviate from nominal by at most δ. For any attainable mean vector m, put

```
u_i = m_i + 1   (i in L)
v_j = 1 − m_j   (j in R).
```

All deficits are nonnegative. For any cross pair,

```
u_i + v_j ≥ 2 − (x_j − x_i + 2δ)/w.                  (1)
```

These inequalities also hold for the mean over repeats even if errors vary. If a side is empty, a constant comparator suffices. Otherwise write a=w−δ and g for the adjoining gap. If g≥2a, place the center of a ramp halfway across the gap and take actual positions shifted outward by δ. A ramp clipped to ±1 matches every step value exactly. No number of independent repeats at these positions distinguishes the two means with the same noise distribution.

Now suppose g<2a. For a real t define

```
u*_i = max(0, x_i + a − t)/w
v*_j = max(0, t − x_j + a)/w.
```

The decreasing left sum minus increasing right sum crosses zero once between min(x_R)−a and max(x_L)+a. This bracket can extend past the proposed split. At the root both sums equal the same positive value h. All deficits are at most 2 because the extreme unscaled deficit is at most 2a−g. The comparator f(y)=clip((y−t)/w,−1,1), evaluated at x_i−δ on L and x_j+δ on R, realizes exactly these means. It obeys the required Lipschitz bound everywhere.

For every pair with both deficits positive, (1) is tight. Multiply (1) minus its value at this solution by u*_i v*_j/h and sum. The result is

```
Σ u*_i (u_i − u*_i) + Σ v*_j (v_j − v*_j) ≥ 0.
```

This is the supporting-plane inequality for least squares, even if the pair constraints describe more vectors than the physical model. Expanding the squared norm of any other deficits proves minimality. Thus d²=Σ(u*_i)²+Σ(v*_j)² is the exact squared distance. The conclusion concerns a bounded-slope **continuous** family that permits a corner. The proof does not require continuous derivatives.

### An independent reduction

Construct y_i=x_i+a on L and y_j=x_j−a on R. Each side is already increasing. Fit one nondecreasing vector to y by ordinary least squares. If the central join is ordered the error is zero. Otherwise pooling adjacent violations produces a single block crossing the join. Its fitted constant is its mean t. It clips the left tail from above and the right head from below. The equality of the two deficit sums is precisely the block mean equation. Divide the norm of the regression residual by w to recover d. The audit uses this calculation on the entire array. The primary calculation solves the balance equation using just the local neighborhood.

## A size-controlled scan and a necessary cost

Assume r repetitions per position and independent normal noise with known standard deviation σ. Consider alternatives with a sharp assignment at the nominal split. Position errors under a general step could invalidate that assignment. The fixed-design power bounds cover the stated assignments only.

For d>0 let m* be the nearest comparator and e=(s−m*)/d. The support inequality above says that the mean of the contrast eᵀ(Ȳ−m*) is nonpositive for every comparator, where Ȳ is the vector of repetition averages. Its standard deviation is σ/√r. At s the mean equals d. Against the particular comparator m*, the Gaussian likelihood ratio is increasing in this same contrast, giving the most powerful one-sided test. Therefore the best known-split power at size α is Φ(√r d/σ − z₁₋α). No unknown-split test valid against all the comparators can exceed this bound at that split. For d=0 even the ideal test has power at most α.

Use the same contrast for every candidate with positive distance. Allocate α/K per candidate, counting every distinct assignment in K including those of zero distance. The union bound controls the chance of declaring any step under the null without independence between candidates. At each positive-distance split the scan has at least the power of its own contrast. At a zero-distance split we report zero as a conservative lower bound. The smallest d controls both worst-case calculations. The two integer repeat requirements bracket what is necessary and sufficient for this specified design. The larger one is not asserted to be optimal. All guarantees are separate by scenario. They do not permit selecting widths, orientations or noise levels from the observed responses.

## Active queries and ambiguous probes

Suppose the noise used for each fresh measurement is independent of the history. Position errors must be bounded before that noise is seen. Start with a bracket containing the true cut. If the midpoint is within δ of it, either enlarged half retains it. Otherwise all r repeats have the same true plateau value even with errors and the correct decision has probability Φ(√r/σ). Multiplying the conditional lower bounds for J rounds gives a retention probability at least Φ(√r/σ)^J. The bracket width obeys B_next ≤ B/2 + δ, yielding the stated formula from an initial width of 5000 µs.

Conditional on all scout outcomes, the final two nominal test positions are fixed. The margin δ+0.125 µs places the actual test positions strictly on opposite sides whenever the bracket succeeded. The step difference is then 2. Under any comparator, even after a failed scout, the test difference is at most b=min(2,(B+4δ+0.25)/w). Independent validation noise has standard deviation σ√(2/n). Conditional size at most 0.05 implies unconditional size at most 0.05. Multiplying the retention bound by the conditional Gaussian power on success gives the registered guarantee. The procedure uses new, selectable physical coordinates. A fixed archive cannot be converted to these probes by sorting, repeating windows or choosing a favorable cut.

When δ≥w, fix a cut c and a single comparator clip((y−c)/w,−1,1). At every queried position x set its actual position to x−δ below c and x+δ otherwise. This rule produces the nominal step value even at the cut. It works for every query path, so a coupling using identical noises produces identical data under adaptive selection as well. This is an obstruction in the allowed error model. A single shared offset would not provide that freedom.
