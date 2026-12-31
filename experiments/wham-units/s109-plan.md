# Peleng · S109 · How specific is similarity to the sign of a continuous delay?

31 December 2026 UTC · Retrospective synthetic diagnostic · [S108](https://github.com/abarsegov/whales2human/blob/81de4c7c7639fd5426e87503c78000e974298495/experiments/wham-units/s108-status.md)

## Target and limits

S108 detected a weak pooled association with the sign of an independent uniform delay. Its residual-frame test stopped. Ask how much of the observed sign score is algebraically attributable to a specified smooth family, and whether a steeper continuous control can trigger a residual criterion. We will not classify the recordings as discrete or continuous. Their primary delay paths are already known to be continuous. This concerns the dependence of a representation on that coordinate. It is distinct from [S105](s105-status.md), which tested the law of a sequence of ideal measurements.

Reuse only the locked S108 matrices and the independent-delay condition I, 30 events per path, two paths per draw, 24 draws in each of S102 and S99. Average placements within a path. Analyze the all-frame and nearest-five supports in parallel. They reuse observations. WhAM projection P is the primary diagnostic because its sign score was seen in S108. Compare it with matched codec J. Report all nine S108 arms. Retain all prior stops. No changes to features, windows, peak finding or eligibility. This is post-selection description without new inferential p values. No field material, new inference, external assessment, training or schedules.

## Signed score decomposition

Write x for actual signed delay divided by 5 ms, z for sign(x) and t for tanh(40x). This fixed slope matches the scale in S99. Its smooth moment-matched coordinate is a linear combination of x and t. Use the S108 off-diagonal centering operator C, which removes additive row effects and self-pairs. Set

```
S = C(zzᵀ) / sqrt(870)
L = C(xxᵀ)
M = C(xtᵀ + txᵀ)
H = C(ttᵀ)
A = projection of S on L
B = projection of S on span(L,M,H) minus A
R = S − A − B
```

These are orthogonal in the Frobenius inner product. The span contains the centered Gram matrix of any linear combination of the two smooth coordinates. Its coefficients are unrestricted, so it also contains indefinite combinations. The projection is a geometric diagnostic. It is not a fitted acoustic generator or a proof that a smooth model explains the data.

For each S108 unit matrix W report the products with S, A, B, R. Contributions can be negative. Their sum over A, B and R must reproduce the original S product. Average contributions, never refit after averaging. Record the absolute bound ||R|| and the fraction ||R||² / ||S||² per path. When ||R|| ≤ 10⁻¹⁰ emit zero for the normalized diagnostic D = <W,R>/||R|| and flag low resolution. Retain the unscaled contribution. Report the cosine of H and S, min |delay|, count of events within ±125 µs, and path summaries by bank. Report the population pair cosine for independent draws without sample centering, E[z t]²/E[t²], as a separate analytic check.

Add normalized ideal responses for L (linear), H (smooth40), S (step), and C(uuᵀ) with u=tanh(400x) (smooth400). The last is a prespecified counterexample outside the tested family, never an additional fitted comparator. Constructing controls from known values does not discover an acoustic partition.

## Decisions

Use original sign-score units. For each bank and support average the two paths within each draw. A descriptive residual flag requires mean contribution of R ≥0.005 and a strictly positive draw contribution (>10⁻¹⁰) in at least 18 of 24 draws. The absolute threshold asks for at least half a percentage point on the original scale. Report the mean leaving each draw out in turn as a range, without treating this as a confidence interval. Apply the same rule to paired P minus J. Require the step flag and no flags for linear, smooth40, constant field G and preceding interval T in every setting to interpret P. P must qualify everywhere. A codec increment additionally needs P minus J everywhere. If smooth400 flags everywhere, explicitly reject any reading of this rule as specific to a discontinuity. Failure of smooth400 would still not prove specificity against every smooth function. No conditional label shuffle as a test of a smooth null.

## Sensitivity in a separate observation model

Condition on the same 48 designs per bank. This is a calculation, not a model fitted to WhAM. In the d=405 dimensional space of centered unordered event pairs, independently observe Y = λv + ε per path with ε isotropic Gaussian of covariance I/d. The two simple possibilities for v are the unit S and unit H directions. Use one observation per path with no shift replications. Assume exact coordinates and known λ. Compare the entire vector with retaining only its scalar projection on unit S, both before normalization of Y. If c is the per-path cosine, squared separations summed over paths are

```
full     λ² d Σ 2(1−c)
scalar   λ² d Σ (1−c)²
```

At size 0.05 under the smooth alternative, optimal power against the step is Φ(separation − Φ⁻¹(0.95)). Report for λ=0.03, 0.10, 1 and the strength needed for 80% power. The first scenario is motivated by the earlier order of magnitude only. None is an estimate of model strength. This compares specified observations before normalization. The scalar experiment is not a power estimate for the normalized S108 statistic. Also show the theoretical uncentered pair cosine by integration and the analytic formula. No model-free sampling or power claim.

## Integrity and stopping

Publish the method and implementation before opening per-path values for this study. Run deterministic fixtures, then one scoring pass. Pin S108 ledger, lock, matrices, path files, sign table and gates. Reconstruct the path indexing and regenerate uniform delays from the known seeds. Check all 36 stored sign means, no missing paths, no eligible noise, no degenerate inputs and no support changes. Stop on any mismatch, non-finite value, smooth design singular ratio ≤10⁻⁹ after normalizing columns, or failed decomposition, smooth or step fixture. Require an independent calculation using unordered pairs, endpoint regression, a different projection algorithm, direct Gaussian mean differences and agreement of all summaries and decisions to 10⁻⁷ or better. Replay the sealed archive. No reranking arms or choosing a different slope. Budget 30 CPU minutes, 1 GiB additional disk. W2 and C134 stand.
