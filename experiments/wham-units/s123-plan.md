# Peleng · S123 · Which signs survive near the smooth transition?

31 December 2026 UTC · [S122 outcome](https://github.com/abarsegov/whales2human/blob/09d66cd4b8e93756e83357f365876339e90d500f/experiments/wham-units/s122-status.md) · [S105](s105-plan.md) · [S119 laws](s119-plan.md)

S122 found a transferable sign response among agreed events. Can the same frozen procedure recover sign near zero, where a smooth transition can differ from a sharp one? Measure abstention as well as errors. Separately calculate the information available to an ideal observer with a prescribed central region of missing signs. Do not identify the ideal observer with WhAM.

## Frozen records and ranges

Use the existing sealed S122 and S121 ranks. No fitting, rotations, recalibration, new model calls or new recordings. Keep S122 orientations fixed across all ranges. Work on the 1,440 independently signed events of S99 condition I for sign tests, using 24 draws of two 30-event paths. All variants of an event stay together. Reconstruct each S122 result and verify the original clocks, eligibility and source pins. The primary sign measurement is the S122 consensus across H2, E2, L2 and both placements. A zero or disagreement anywhere abstains. Preserve single-axis controls H1, H2, E2, L2, B2, D2, U (four-band acoustic), T (preceding interval), Y (signed truth), M (folded truth) and the descriptive P combination. No noise-only series passed the original eligibility rule.

Absolute delays range from zero to 5 ms. Predefine inclusive prefixes at 125, 250 and 1,000 µs. These use the S105 central scale, a doubled scale and the earlier 1 ms separation reference. The fixed smooth law uses tanh(40x) where x is signed delay divided by 5 ms, so 125 µs corresponds to one unit of its argument. Also report disjoint bins ending at those cuts and 5,000 µs. Do not tune a cutoff, polarity or operating point from the results.

For every range report total events, correct, incorrect, unanswered, coverage, accuracy among answers and net correct fraction (correct minus incorrect, divided by all events). Absences are not errors. Leave conditional accuracy undefined for no answers. Use the exact two-sided fair-coin tail on answered events, which also pays for the previous two-way orientation choice. Under the sharp null the full score and response arrays are invariant to all tested signs conditional on magnitudes, nuisance and other signs. The I generator supplies independent signs. Ordinary binomial sampling of model errors is not assumed. This tests the whole pipeline, including selection.

Apply four nominal tests at 0.0125 each. The first three ask if consensus transfers in each prefix with the same orientation, ≥60% coverage, ≥60% accuracy among answers and the specified tail. The fourth compares net correct fractions for |delay| >1 ms versus ≤1 ms within each draw. Count strictly better and strictly worse draws, keeping ties in the denominator. Use twice the fair upper tail at the larger count under 24 independent draws where each directional probability is at most one half. Require the registered outer direction and at least 0.20 median improvement. Charges for the two possible global orientations are included. Report the acoustic comparison descriptively. Require Y and U to pass the three prefix checks and T and M to pass none for interpretation. Retain all registered ranges even on a stop. No post hoc orientation or threshold changes.

## Where information about the sign laws resides

Measure expected log likelihood ratio in nats, D(G||S), for a single ideal 30-event path. G and S have common iid uniform magnitudes m on [0,1]. Given the magnitudes, consecutive flips are independent with probabilities 0.9 and 0.5+0.4 f(m) f(m′) respectively. Both start fair. Use the pinned S119 function f(m)=A tanh(40m)+Bm. Confirm normalization, oddness and 0≤F=f/A≤1 on positive arguments, with ρ=0.8 A²<1.

At each cutoff c in {0, 125, 250, 1000} divided by 5000, retain **every true magnitude**, erasing only signs for m≤c. Compute the residual divergence including information across erased signs. Within a gap of k edges between consecutive visible signs the sign products are products of the k independent flip factors. After a common parity correction their means are

    a = 0.8^k
    b = ρ^k F(m_start) F(m_end) product_interior F(m)^2.

The initial visible sign is fair. Conditional on magnitudes, flip products in disjoint gaps are independent. Thus sum (30−k) times the unconditional expected contribution of the visible endpoint pattern for k=1,…,29. The binary divergence with sign means a and b is

    C(a) + sum_{n>=1} u_n b^n/n
    C(a) = [(1+a) log(1+a)+(1−a) log(1−a)]/2
    u_n = 1 for even n, −a for odd n.

Multiply C by (1−c)^2 c^(k−1). Replace each b^n by ρ^(kn) times the square of the integral of F^n over [c,1], times the integral of F^(2n) over [0,c] raised to k−1. Include zero-length interior products as one. Use 512 terms and 192-node Gauss–Legendre integration split at all specified cutoffs. Bound the absolute truncation error by 29 ρ^513/(513(1−ρ)). Report total, adjacent-only and longer-gap contributions and the fraction retained. These are information diagnostics for two simple laws. They do not estimate classifier accuracy or a general discontinuity.

For context, calculate the physical conditional divergence of each of the 1,392 actual adjacent transitions in G, S and I separately. For the consensus, H2 and U report counts and shares of this divergence weight where both signs are reported and the **relative** sign is correct, incorrect or unavailable. A simultaneous sign reversal leaves the relative sign unchanged. This allocation of true-input weights is descriptive. Selection depends on responses and there may be information in missingness, context or continuous scores. Do not interpret it as measured model information, a bound on WhAM or a new law test.

## Verification and stopping

Freeze code before opening the new breakdowns. Check toy sign tables, bins, disagreement, exact tails and short-path hidden-sign sums by exhaustive enumeration. Independently reconstruct the empirical tables and S122 totals, compare moment integration with adaptive quadrature and a second expansion or summation, and verify the adjacent contribution by direct binary divergence integration. Require identical counts, orientations and decisions, agreement to 10⁻⁸ otherwise, nonincreasing residual information and a verified series remainder below 10⁻¹². Stop on integrity, coverage, control or verification failure. One evaluation, an independent verification and one clean archive replay. Budget 60 CPU minutes and 128 MiB extra retained. This is known synthetic development data with matched training and synchronized automatic masks. No external assessments or field conclusions. W2, C134 and earlier stops stand.
