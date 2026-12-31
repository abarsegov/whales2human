# Peleng · S120 · What is lost by counting only wins?

31 December 2026 UTC · [S119 stop](https://github.com/abarsegov/whales2human/blob/92dbe889fa5402a87ebfcc7bc73140ddb89bfe54/experiments/wham-units/s119-status.md) · [Fixed scoring functions](s119_core.py)

S119 discarded the size of every score difference. Estimate the effect of aggregation on a new matched simulation. Separately audit the **already scored** WhAM paths without changing any S119 stop. This experiment adds no recordings, new WhAM inference, fitted directions, tuning or external evaluations.

## Fresh matched experiments

Run 1,024 independent trials with 48 independent pairs in each trial, 30 events per path. Use PCG64 seeds [261231120, trial, stream]. Within a trial each stream supplies an array of 48 × 30 uniform draws. Stream 0 gives common magnitudes in (0,1). Streams 1, 2 and 3 supply the sign chains G, S and I exactly as in [S119](s119-plan.md). Initialize at a fair sign. G switches with probability 0.9, S with 0.5 + 0.4 f(m) f(m′) at adjacent magnitudes and I with 0.5. G and S match the two adjacent moments described in S99. G is shared by both comparisons. For negative controls, use the first column of independent streams 4 and 5 for random within-pair swaps on the two contrasts, reversing when the uniform is below 0.5. Check a magnitude-only measurement gives identical paths.

Use the pinned S119 score functions E (known physical calibration) and A (unknown affine origin, gain and polarity with the same fixed numerical rule). Compare G to S and G to I separately. Let D equal the G path score minus the comparator path score for each contrast. For each method compare three prespecified tests at one-sided level 0.025 per contrast.

1. W counts D > 10⁻⁹ out of all 48, including ties as nonwins, as in S119.
2. F uses the conditional fair sign test with ties |D| ≤ 10⁻⁹ contributing zero.
3. Q weights by the size of D. Use the odd integer score sign(D) floor(16 tanh(|D|/2) + 0.5). For E, tanh(D/2) equals twice the posterior probability of the observed orientation minus one under equal orientation priors for the specified matched alternative. Q is bounded and requires no learned scale. No optimality claim for Q or for the approximate A measurement.

For F and Q calculate the exact inclusive upper tail of the sum over all independent within-pair swaps, including all ties. Under the conditional null each pair order is fair independently given the unordered pairs. For signed integer weights w, swapping a subset J decreases the observed sum by 2 sum_{j in J} w_j. Count subsets with sum ≤ 0. Equivalently sum the coefficients of the product of (1 + x^|w_i|) through the total absolute negative weight. Use integer counts over 2^48, including zero weights. No assumption of independence between contrasts.

## Information bound for G versus S

With both true 30-event paths known, their magnitudes coincide and each law has the same marginal law for that magnitude vector. Under the specified alternative the log probability of any assignment relative to the actual assignment is minus the sum of E differences over the flipped subset. Thus the conditional most powerful level-0.025 test orders by this loss from smallest to largest, randomizing at the boundary if needed. Its power is an upper limit for methods on these observed paths required to have conditional size at most 0.025 in every unordered set. It is not a bound for all designs or other alternatives.

Bound its power without enumerating 2^48 assignments. A trial is a definite rejection if the inclusive subset count using floor(64(D−10⁻⁸)) is ≤ 2^48/40. A trial is a possible rejection if the strictly negative subset count using ceil(64(D+10⁻⁸)) is < 2^48/40. The first overcounts assignments at least as likely, the second undercounts strictly better assignments. This numerical bracket assumes per-pair absolute score error at most 10⁻⁸. Check by independently computing E on every fresh path. No tie breaking by observed outcomes.

## Prespecified decisions

For each of E and A and each of W, F, Q record all 1,024 outcomes for G versus S, G versus I and joint success (both comparisons pass). Add the two conditional optimum indicators. Use two-sided Clopper–Pearson intervals with equal Bonferroni allocation over the 20 rates for simultaneous 99% coverage. Only the A G-versus-S comparison of Q against F tests the proposed improvement from size. Report both discordance counts and the one-sided exact binomial test on discordant trials at 0.025. F isolates the effect of discarding ties from weighting. Report the W comparison descriptively. Require a lower joint bound of at least 80% for adequate prospective Q power under A. Retain the S119 stop regardless of power.

On both random-orientation controls under A/Q, check for excessive rejection by the upper binomial tail with 1,024 trials and probability 0.025. Stop on either p ≤ 0.005, any magnitude-only difference, or a violation of the optimum bracket. No reseeding, choice of score or tuning after the run.

## Retrospective WhAM diagnostic

Read the sealed S119 archival scores for H, B, D, U, T, Y and M. Their magnitudes were **not matched**. At each pair and contrast form D at both placements and both fixed integration resolutions. To count a signed contribution require the same strict direction at all four values. Give it the smallest absolute difference among the four with that direction. Otherwise set it to zero. This summary reverses under a whole-pair swap. Use F and Q only. Report the separate Q counts at each resolution using both placements as a sensitivity check. No selection of a placement or resolution. The historical calibration and control failures remain binding even if a retrospective tail is small. No model expenditure, field conclusion or attribution of units.

## Engineering and stopping

Freeze implementation and run data-free fixtures before simulations. Verify small exact enumerations, ties, signs, the orientation likelihood identity and both integer bounds. Regenerate all fresh chains, check E, independently recompute A on the first four trials and check every test by separate integer arithmetic. Check the pilot mapping, pins and previous verdict. Require exact integer counts and decisions, score differences within 10⁻⁸ and probability summaries within 10⁻⁸. One simulation and archival pass, one verification and one replay from a clean extracted archive. Stop on verification failure, controls or budget breach. Limit 120 CPU minutes and 256 MiB retained. Earlier holds including W2 and C134 stand.
