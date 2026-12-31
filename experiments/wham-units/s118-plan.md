# Peleng · S118 · Transfer under frequent sign switching and a separate temporal test

31 December 2026 UTC · [S117](https://github.com/abarsegov/whales2human/blob/23270aa6e255e009bb94efed7e796ffb48145a5f/experiments/wham-units/s117-status.md) · [S99 generator](s99_source.py) · [S99 protocol](s99-plan.md)

## Two distinct questions

Does the exact S117 result survive a change to the temporal law and a second set of nuisance realizations? Does the same scalar WhAM projection show evidence of the planted alternation in event order, including against a matched smooth process? Keep the two endpoints separate. Magnitude sensitivity alone cannot diagnose a temporal switch.

Use the fixed S112 projections, SHA256 b6cd0ecac47638ef61ad561aa6c15058cb561678a0b7347da0088bdca870832b, with no fitting or new model calls. These are known S99 development simulations with shared nuisance across conditions. Matched S102 training for H used extra grouping. The S115 and S116 split and S117 statistic were developed on this archive. No new external test, field evidence or change of prior holds including W2 and C134. Freeze this plan and implementation before scoring. Lock a single scalar lag statistic for every eligible anonymous S99 score array before opening assignments or synthetic delays in this scoring pass. Hash checks are allowed. Keep all held paths, no threshold tuning and no adaptive score choice.

## Generator and eligibility

Verify the original source and truth pins, S112 automatic detector coverage, shared noise abstention, S99 condition indexing, duplication safeguards and independent reconstruction of all input paths. G, C, S and I denote the four conditions. Draws 0–23 each contain two separately seeded paths of 30 events. Each path has placements at 0 and 30 ms. At a given path index timing, gain, phase, noise and edges are matched across conditions. These placements are not independent observations.

G draws an initial fair sign, flips it at each subsequent event with probability 0.9 and uses independent uniform magnitudes. I has independent uniform signed delays. Conditioning on the complete sign sequence thus still permits independent within-path magnitude permutations for either law under the S117 sharp null. C transforms a Gaussian autoregression. S uses a continuous transition density (1 − 0.8 f(x) f(y))/2 on [−1,1] with odd f. Neither C nor S is used for the conditional common-cut scan. In S the two densities at the positive and negative versions of any magnitude sum to one. Its magnitudes alone are independent uniform, yet conditioning on the sign path can change their law.

## Primary transfer, no changes to the partition test

Repeat S117 on three panels, each containing 12 whole draws, two paths per draw, 720 magnitudes and two placements. Do not pool the panels.

| Name | Condition and draws | Relation to the S117 reference I12 |
|---|---|---|
| G12 | G, 12–23 | New sign law and different magnitudes, same nuisance as reference |
| I00 | I, 0–11 | Same law, other nuisance draws |
| G00 | G, 0–11 | Both sets of changes, nuisance matched to I00 |

Import the pinned S117 reference I12 as a comparator. Use the original [S117 algorithm](s117_score.py) unchanged. H is primary, B unmatched, D codec, T preceding interval, M exact magnitude, K three levels and V four. For each placement separately exhaust all 258,841 assignments with up to two common magnitude cuts. Sort increasing magnitudes inside path × sign × interval. Compare each new score to prior scores of the cell using insertion ranks, slot order for tied scores and abstention for a central rank. Conditional signs of noncentral ranks are independent fair coins under the fixed-cut null. Take exact two-sided binomial probabilities and the largest across assignments and placements. Require p ≤1/80 everywhere with a common nonzero direction and the same negative sign as H in I12.

M must pass, K and T must fail in each panel. Report V without requiring detection of a four-level response. Transfer requires every new H panel to satisfy the unchanged decision and direction, with successful controls. Record every count, scan maxima, first maximizing assignments, both-placement totals and gates. Report realized physical sign changes per panel. No claim that the H response has any specific number of levels. The test applies only to shared thresholds and joint invariance of scores and eligibility to within-cell magnitude reassignment.

## Secondary temporal response

This test receives no event signs, magnitudes, waveforms, labels or absolute event times. Keep automatic event order within each path. For each eligible score vector of length n = 30, let r be midranks centered at (n+1)/2. Require positive rank variance. Use one statistic, unchanged by strictly monotone transformations or polarity reversal.

```
L = ( n × sum(r[t] r[t+1]) / sum(r[t]²) + 1 ) / (n − 1).
```

The numerator product sum has n−1 terms. Under uniform permutation of the scores its expectation is −sum(r²)/n, making L zero in expectation. Negative L indicates alternation and positive L indicates persistence. The statistic tests lag dependence in rank order. It cannot prove a discontinuity.

After the anonymous lock, average the two paths within each draw separately per placement, using all 24 draws. Use H, B, D, U (four-band acoustic) and T. Add truth fixtures Y (signed delay) and M (magnitude) with identical values at both placements. Report generator means separately at both placements. Check five paired contrasts G−I, C−I, S−I, G−C and G−S. Differences pair the same draw and placement. A positive draw has both differences >10⁻¹² and a negative draw has both <−10⁻¹². All other draws stay in the denominator. Set k to the larger directional count, p to twice the binomial upper tail at k with 24 trials and probability 1/2, capped at one. This bounds the two directional tests under independent draws when each joint directional probability is at most one half. No independence across placements, laws or contrasts is assumed.

Require p ≤0.01 and median differences at both placements of at least 0.10 in the winning direction. Only the five H contrasts carry the prespecified interpretation, with a union bound of 0.05 for this test family in a fixed study. Report all controls. Require Y to detect negative G−I and T to show no qualifying contrast for a temporal interpretation. Call alternation detected only if H G−I passes in the negative direction. To separate the planted alternation from both smooth alternatives also require H G−C and G−S to pass in the same negative direction. Report C−I and S−I separately. The mechanism-specific interpretation must stop if any required comparison fails. A temporal effect on a smooth control is possible. The exact signed and magnitude controls describe what these summaries can resolve.

## Verification and budget

Check source pinning, lag expectation by exhaustive permutation, ties, polarity invariance, panel indexing, discordant placements, conditional sign logic and S117 fixtures before scoring. Verify all three new vote arrays independently with local ordered lists and Pascal probabilities. Independently recompute the lag statistic by counting pairwise ranks, tabulate differences and check the directional p values by direct binomial sums. Require exact integers, masks, assignments and decisions and agreement within 10⁻⁸ otherwise. Stop interpretation on missing coverage, control failure, numerical discrepancies or budget failure. One anonymous lock, one evaluation, one independent verifier and extracted replay with verification. Budget 80 CPU minutes and 256 MiB extra retained disk. Do not rerun the previous reference to seek a better split.
