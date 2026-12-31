# Peleng · S117 · Can any two common magnitude cuts explain the ordering?

31 December 2026 UTC · [S116 report](https://github.com/abarsegov/whales2human/blob/2511f6fadd5a7f45f6b8a6858095e18ade2d1a85/experiments/wham-units/s116-status.md) · [S99 design](s99-plan.md)

## Scope and inputs

S116 could not exclude a response to three contiguous magnitude intervals with two unknown cuts. One of its three diagnostic bands showed weak order. Replace that sufficient check with a direct test of every distinct partition. No fitted detector, new layer, orientation, intervention or field input. This is a diagnostic of how synthetic variation affects the S112 scores. It uses known delays for evaluation only. S116 and earlier results on this development bank are known. Error calculations for a fixed design cannot repair retrospective study selection.

Keep the S116 evaluation half of S99 condition I, draws 12–23, both recordings per draw, 30 automatically detected events each, both placements. Use H from WhAM block 10 with synthetic grouping during training as the primary score. B, D and T are the unmatched WhAM, codec and preceding-interval comparisons. Check S116, S115 and source pins, detector coverage, uniqueness and noise abstention. No fitting on any part of S99. The original model and study holds including S102, S114, S115, W2 and C134 remain.

## Hypothesis and enumeration

Let y be the independent uniform signed delay. Consider any fixed partition of |y| into at most three contiguous intervals with the same boundaries across both signs, all paths, events and placements. Under the sharp null for that partition, reassigning the measured magnitudes arbitrarily inside each recording × sign × interval cell leaves all scores and eligibility unchanged. Allow nuisance and path or sign effects. This concerns sufficiency of a common quantization for the dependence on |y|. It does not forbid additional structure unrelated to the magnitude or test every model of discrete units.

Sort the 720 held events by magnitude in increasing order. Require unique nonzero magnitudes. Enumerate one uncut assignment, all 719 single cuts and all 258,121 pairs of distinct cuts in the 719 internal gaps. Empty levels reduce to an assignment with fewer cuts. A cut position denotes the count of observations to its left. Every possible observed assignment is included. Within each cut count enumerate positions in ascending lexicographic order. Record the maximum conditional p value and a first witness by this order. A witness is not an estimated physical boundary.

## One exact conditional statistic

Use the two placements separately. Within each cell order events by increasing magnitude. Fix a total order of the scores by increasing score, breaking exact ties by increasing chronological slot index, before using the physical order. Report exact tied score pair counts within recording and sign, before cutting. Tie ordering is fixed under the null. In particular this gives a random-order reference rather than treating tied fixture scores as evidence of perfect order.

Insert the events in magnitude order. When the j-th event arrives, let R be the rank of its score among the first j scores, starting at 1. Give one positive vote if 2R > j+1, one negative vote if 2R < j+1, otherwise abstain. Equivalently, use the sign of its net wins against the preceding lower-magnitude events of that cell. The first event never votes. All prior events can be reused to compute this rank. Do not count pairwise comparisons as independent trials.

Under a fixed valid partition condition on the magnitudes as unordered sets in each cell, signs, slot identities, nuisance, coverage and fixed score orders. Independent continuous draws and the stated invariance imply uniformly random magnitude orders independently across cells. A uniform permutation corresponds bijectively to a sequence of successive ranks Rⱼ, each independently uniform on 1,…,j. Conditional on the abstention pattern the remaining signs are independent fair coins. This holds even if the fixed score order includes slot-based tie breaks. It does not assert that the two placements are independent.

If w and l are the totals of positive and negative votes, N = w+l, use the exact two-sided binomial probability

```
p = min(1, 2 × sum_{k=0}^{min(w,l)} choose(N,k) / 2^N).
```

Use p = 1 for no votes. Every even insertion must vote. There are at most 144 cells so N must be at least 288. The fixed-partition probability conditions on that partition only. For the composite null, take the **largest** p across all assignments and placements. If a true pair of boundaries exists, its observed assignment is present. Rejection implies rejection at that fixed pair, so no search for a small p is involved. No independence between partitions is needed.

## Decision and reporting

For H require the largest p ≤1/80 across both placements and all partitions, with the same strictly nonzero sign of w−l throughout. Require successful controls. Report each placement by exact number of cuts with counts above the p threshold, direction counts, N range and the first maximizing witness. Report how many partitions clear the threshold in both placements with a common nonzero direction within that partition. These counts measure sensitivity to the assignment. They are not posterior weights or frequencies of independent tests.

Use magnitude M at both placements as a positive control. Use three-level K cut at 1250 and 3750 µs, and four-level V cut at the centers of the S116 thirds (5000/6, 2500, 25000/6 µs). Use upward assignments for equality. M must pass. K and T must fail the overall rule. Report V descriptively because a four-level alternative is outside the null but may be hard to detect. Failure to reject does not establish a partition. Even rejection does not distinguish smooth coding from a finer quantization.

## Numerical contract and stop

Freeze the plan and code before the score. Verify the conditional law by exhaustive small permutations, including score ties and abstentions. Check enumeration and segment counts against brute force on a fixture with mixed cells. Compute the main probabilities with integer binomial sums on a shared dyadic denominator, including exact threshold and maximum comparisons. Use interval tables and retain every pair of vote counts in a local array. An independent verifier must reconstruct the synthetic paths and detector eligibility, recompute the complete vote arrays using a different algorithm, verify exact extremal witnesses and all decisions, and cross-check probability calculations. Require exact counts and decisions and numerical agreement within 10⁻⁸. Verify all input hashes, deterministic replay from an extracted archive and no unregistered score changes. Stop interpretation on failed controls, degeneracy, discrepancies or budget overrun. One score, one audit and compact replay including verification. Budget 60 CPU minutes and 160 MiB additional retained disk. No threshold or test revision after inspection.
