# Peleng · S119 · Matched magnitudes and an unknown measurement origin

31 December 2026 UTC · [S118](https://github.com/abarsegov/whales2human/blob/42c8c2c88753ea978136a3f22037be77213c3ab0/experiments/wham-units/s118-status.md) · [S105](s105-status.md) · [Generator](s99_source.py)

S118 found an imbalance in absolute-delay paths despite identical population laws. Test whether a different temporal statistic could distinguish two specified sign dynamics with *exactly the same magnitudes at every event*. Evaluate the cost of losing a path's origin, scale and polarity. Keep simulations separate from a retrospective diagnostic on existing S112 projections, whose original waveforms did **not** match magnitudes. The study cannot identify a general discontinuity. No new inference, fitting, field data, held evaluations, change of earlier stops or schedules.

## Matched design

Generate 16,384 independent sets of 30-event paths in blocks of 128 with NumPy PCG64 seeds [261231119, block, stream]. Stream 0 gives a 128 by 30 matrix of independent uniform magnitudes in (0,1). Share these magnitudes exactly within a set. Streams 1–5 give independent uniform matrices of the same shape for G, S, I, a second S and a second I. The first column determines an equiprobable initial sign, the rest determine sign switches by comparing to the probabilities below. A uniform draw below the threshold reverses the previous sign, starting at +1. Multiply by the magnitudes to obtain signed positions x on [−1,1].

* G switches with probability 0.9.
* I switches with probability 0.5.
* S switches with probability 0.5 + 0.4 f(m) f(m′) for the successive magnitudes m,m′. As in S99, f(u)=a tanh(40u)+bu is odd with integrals of f and u f over [0,1] equal to 1 and 1/2 respectively.

Conditional independence of the flip coins given magnitudes gives exactly the S99 signed transition density (1 − 0.8 f(x) f(x′))/2 with respect to Lebesgue measure. Odd symmetry normalizes it at each x. G uses sign in place of f. Thus G and S have equal expected adjacent sign products and equal expected adjacent signed-delay products, but different transition profiles near zero. Path labels are never used within a scoring function.

## Scores fixed before simulation

Write K_h(x) for the product of 29 factors 1 − 0.8 h(x_i) h(x_{i+1}). These are path densities relative to the independent signed uniform law. Each path yields two scores, for G against S and G against I. Larger values favor G.

* E uses the known signed coordinates and reports log K_sign − log K_f and log K_sign.
* A is primary. It observes a single scalar series with unknown affine origin, gain and polarity. Normalize to z by subtracting the midrange and dividing by the half-range. Replace each K in E by its mean over x=t+r z for 0<r<1 and |t|<1−r, weighted by r^(n−2), n=30. The extrema fix two coordinates, leaving n−2 scaled coordinates. This gives the likelihood of the normalized shape relative to its independent-uniform counterpart, marginalizing over feasible extrema. It requires no other recording. Jointly paired shapes can carry extra information, so no paired optimality is claimed.
* Compute the G integral by splitting q=−t/r at every z_i with density (n−1)(1+|q|)^(−n)/2. Compute the S integral with a **fixed numerical rule**, 16 Gauss–Jacobi nodes for r distributed Beta(n−1,2) and 32 Gauss–Legendre nodes for t/(1−r) uniform on [−1,1]. This quadrature defines the operational score. Report sensitivity using 32 by 64 nodes on the first two simulation blocks and the entire archive. Do not switch estimators after seeing scores.
* L uses the negative centered adjacent midrank statistic of S118 for both comparisons. M applies A to absolute values only and must tie on every matched comparison. M needs only one evaluation per shared magnitude row.

## Decisions and precision

Per comparison, count only strict victories above 10⁻⁹ in the expected direction. Report losses below −10⁻⁹ and retain ties as nonwins. The paired one-sided sign bound is the Binomial(n, 1/2) tail at the win count for independent pairs with per-pair win probability at most 1/2 under the null. Label exchangeability within a pair suffices. Matching magnitudes alone does not imply that null. Use 0.025 for each of two comparisons. A future idealized test requires both, with 48 independent pairs and no placement loss. Also report prospective power at 192 and 768 pairs with the same rule. Never count two placements as two pairs.

Report simultaneous 99% Clopper–Pearson bounds with Bonferroni allocation across 10 win probabilities (four methods by two comparisons plus two null checks). Transform win bounds by the binomial upper tail at the fixed critical count. For the two A comparisons report bounds on the chance of passing both via the Fréchet bounds, without assuming independence. Require the joint lower bound to reach 80% at 48 pairs for a small matched follow-up. Check null symmetry for A by comparing the two S paths and the two I paths using their respective scores. Require the conditional two-sided fair-coin test on nonties to have p>0.005 in each. Require M to have zero nonties. No seed changes.

## Existing frozen WhAM diagnostic

Lock A scores for every eligible anonymous S112 series before opening assignments for this pass. Check S112 input, coverage and noise masks, hashes and S118 pins. Use H (matched WhAM), B (unmatched), D (codec), U (four acoustic bands), T (preceding interval) plus Y (true signed delays) and M (unsigned). For G vs S and G vs I use both placements within each of 48 paths (24 independent draws by two separately seeded renderings). A win requires both differences above 10⁻⁹. Report both win counts separately, joint wins, joint losses, other, and the nominal one-sided bound. Draws share nuisance across laws and renderings have different noise scales. The simulations' power cannot be assigned to this archive. No new comparison to C. Interpret the pilot only as a retrospective diagnostic. Require Y to pass both and T and M to pass neither for a positive interpretation. No model expenditure based on this score unless the prospective A gate and both pilot H comparisons with controls pass.

## Verification and limits

Freeze code before scoring. Test the transformation under offsets, gains, reversal and polarity, ties, generator algebra, analytic G integral and a small exhaustive sign enumeration. Verify probability and power summaries independently. Reconstruct the seeded paths and recompute the two density integrals by a different formulation on the first two blocks and all eligible archive series. Require matching directional decisions, score agreement within 10⁻⁷ for the fixed rule, and summary floats within 10⁻⁸. For the denser rule require at most 1% changed simulation decisions and at most one joint pilot win changed per method and contrast with no change to pilot decisions. Check the projection mapping, detector counts, synthetic clocks, source pins, placebo, nulls, all counts and gates. Stop interpretation on check or budget failure. One anonymous lock, one simulation and pilot pass, one verification and one clean extracted replay. Budget 90 CPU minutes and 256 MiB retained. No tuning after observing outcomes. W2 and C134 stand.
