# Peleng · S133 · When does a smoothness bound give a measurable gap?

31 December 2026 UTC · [S99 finite-sample limit](s99-limit.md) · [S129 finite grids](s129-proof.md) · [S131 resolution](s131-status.md) · [S132 sampling](s132-status.md)

S129 excludes exact agreement at the first two sign lags for a continuous reversible transition with the sharp process G. It does not say how far apart the two laws must be. S131–132 show why we need to distinguish information about the physical variable from a detector operating on the model.

**Scope.** Prove or withdraw the proposed sharp lower bound below. No recorded responses, field data, model calls, assumed WhAM accuracy, fit or new signals. This is a mathematical follow-up. The candidate formulas were derived before registration. Only their exact verification and illustrative tables are prospective.

## Candidate claim

Take a stationary reversible Markov chain of signed delays X in [−1,1] with uniform probability μ, sign σ and transition P. Fix E[σ(X₀)σ(X₁)] = −ρ, ρ = 4/5. Assume the conditional mean f = −Pσ has Lipschitz constant at most L with respect to X. Seek the least possible lag-two excess D = E[σ(X₀)σ(X₂)] − ρ². The proposed optimum is attained at the clipped linear response f(x) = clip(Lx,−c,c), with ρ = c − c²/(2L), ρ < c ≤ 1. Derive the feasibility threshold and check sharpness by constructing an actual transition density, including the threshold case. Examine a stronger subcase which also matches the adjacent signed-delay correlation −3/5 for c ≤ 161/200.

Give an observation counterexample with independent symmetric sign flips of probability 1/100 on the true sharp process. Do not assume WhAM has this error model. Show which inference fails if true signs, a bound in physical units, reversibility or the Markov state are missing.

## Checks committed before calculation

* Use rational arithmetic for c = 1, 9/10, 17/20, 161/200, 801/1000 and 8001/10000. The last three are also the stronger cases. Report L, the distance from zero to saturation for a 5 ms half-range, D and the lag-two moment. No selection of the largest effect.
* Compute the analytic profiles and transition coefficients. Independently integrate the piecewise polynomial density on the four intervals split by zero and the two saturation points. Check all cells for nonnegativity at every rectangle corner, symmetry, row normalization, conditional sign mean, lag-one and lag-two sign correlations, and the adjacent physical moment in the stronger cases. Use a direct three-position calculation for lag two. Compare every result as a rational number. Check both an impossible slope and a deliberately invalid transition. Confirm the sign-flip example by enumeration.
* Keep one exact calculation, one distinct verification algorithm, one clean replay, 10 CPU minutes and 16 MiB retained. Stop on any failed identity, unsupported constructive step or hash change. Record issues before any repair. No response evaluation or new hypothesis testing. Preserve all earlier stops, W2 and C134. No externally validated or field claim follows.
