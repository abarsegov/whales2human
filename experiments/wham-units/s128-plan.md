# Peleng · S128 · Which physical information and which calibration does the smooth comparison need?

31 December 2026 UTC · [S127 result](https://github.com/abarsegov/whales2human/blob/c868491bcdb9e54643e64a8a957cee010148f627/experiments/wham-units/s127-status.md) · [S127 filter](s127-plan.md) · [Matched magnitudes](s119-plan.md)

S127's joint WhAM observation failed to discriminate G from S. True sign with five physical magnitude ranges Q passed. Separate the two coordinates by substitution on that archive. Then test the effect of bin boundaries and calibration on new synthetic paths with no embeddings. These are diagnostics of supplied transition laws. No new WhAM inference, field inputs, external assessment, claim of discrete units or release of prior stops.

## A. Replace components on the known development archive

Pin S127 and require its J stop and Q success. Keep its population prior and integrated moments for ten physical states, the Cartesian product of sign and magnitude bin. Its Q cuts in µs are 125, 250, 1000, 3000, 5000 inclusive on the right. Let h be the H1 code with four levels, v the H2 sign code with three levels including disagreement. Use exactly the S127 smoothed table T(h,v | sign,bin) learned from I in the opposite half of the archive. Reuse its moment filter, without any new fitted view. For each method obtain posterior physical-state weights proportional to prior times the following likelihood.

* J keeps the joint observed code and its likelihood T.
* A substitutes the true sign. Keep h and sum T over all v, excluding physical states of the wrong sign.
* B substitutes the true magnitude bin. Keep v including missing, sum T over all h and exclude states outside the true bin.
* Q substitutes both. Only the exact physical state is possible.
* D observes Q but treats its deterministic mapping as unknown. Use the same add-one-half procedure as S127 on a 10 by 10 physical state versus observed code table from the opposite half's 720 I events. There are no structural zero constraints in this deliberately misspecified calibration.
* W uses exact sign and five equal-width absolute-delay ranges ending at 1, 2, 3, 4, 5 ms. Integrate over these ranges with the uniform prior. F repeats the D procedure using W ranges for both the latent and observed bins.
* Z uses sign alone and integrates over the entire magnitude interval. E uses exact physical delay. As a separate check, hiding signs and giving only the true Q magnitude range must yield zero contrast.

Reconstruct J, Q and E against the original sealed scores or draw-level contrasts. Keep all 30 positions. For G against S report total and half totals, wins, exact paired p and orientation log loss for all nine rows. Report the changes in mean loss from J to A, B and Q and the interaction loss(Q)−loss(A)−loss(B)+loss(J). These results describe oracle substitutions on known data. They do not estimate causal effects of training changes. A and B assume knowledge of a physical coordinate at scoring. No selection or inference across these rows.

## B. New matched simulation without WhAM

Independently generate 1,024 experiments of 24 draws. Each draw supplies two independent recording triples of length 30. Within each triple match every true magnitude between G, S and S′, with independent initial signs and transition coins. Use PCG64 [261231128, experiment, stream] with zero-based experiment indices. Stream 0 gives uniform magnitudes as 24 × 2 × 30 in row-major order. Streams 1, 2 and 3 give equally shaped uniform coins. Initial sign is negative below .5. Subsequent flip probabilities are .9 for G and .5 + .4 f(m) f(m′) for S and S′, with the fixed S119 smooth function. Use strict inequalities.

For each experiment generate **two new** independent calibration vectors of 720 signed uniform delays on [−1,1] from twice the PCG64 uniform minus one, streams 4 and 5. Use stream 4 for draws 0–11 and 5 for draws 12–23. Share the vectors across D and F. Calibration samples are independent of every test draw and renewed across experiments. Q, W, Z and E use known mappings. N is the S versus S′ null scored by Q. Evaluate Q, D, W, F, Z, E and N on the same matched panels. No response noise from an assumed model of WhAM. This tests information available under ideal observation restrictions and the specified calibration procedure only.

## Endpoints and checks

For each recording compute the G minus S log score with the S127 moment recursion. Reset between recordings. Sum the two recording differences per draw and compare G minus S, or S minus S′ for N. Multiply each draw difference by 10⁸ and round to nearest with ties away from zero. Count the inclusive upper tail of the sum over all 2²⁴ whole-draw sign flips. The orientation test assumes exchangeability within each draw under the null. A success requires a positive rounded total, p ≤ .025 and positive unrounded totals for both halves. Keep all ties and report rates for the ungated test and both half signs, plus mean log(1+exp(−D)) across unrounded draw differences D.

For the seven success rates use simultaneous two-sided 99% Clopper–Pearson intervals with .01/14 per tail. Require E lower bound ≥ .80 and N upper binomial tail at the nominal .025 rate ≥ .01. Require zero folded contrasts. Stop interpretation on control failure. Require lower bound ≥ .80 to call a physical observation sufficiently powerful at this design. Compare Q−W, Q−D, W−F and Q−Z success indicators with two-sided exact fair-coin tests on discordant experiments, threshold .01/4 each. Report both gain and loss counts. These compare complete specified procedures. Failure to reject cannot establish equality.

Freeze this plan and implementation before any new substitution or simulation outcomes. Check hand cases of summation, hiding the sign, empty calibration bins, kernel direction, boundaries, identity emissions and exact tails. Independently regenerate the archive substitutions and fresh matched draws, recompute moments with adaptive integration and a separate filter, and verify all rounded differences, exact tails, endpoints and decisions. Require identical discrete outputs and numerical errors ≤10⁻⁸. Stop on integrity failure. One evaluation, one independent audit and one clean replay, budget 90 CPU minutes and 128 MiB additional retained. Synthetic development only. W2, C134 and all earlier stops stand.
