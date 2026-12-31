# Peleng · S116 · Rank errors and a three-level explanation with unknown boundaries

31 December 2026 UTC · [S115](https://github.com/abarsegov/whales2human/blob/11266ff535c507eaafac6aff4d7d24d3a81088eb/experiments/wham-units/s115-status.md) · [S113](s113-status.md) · [S99 generator](s99-plan.md)

## Questions and limits

First, does using the folded rank of an acoustic measurement instead of the actual magnitude explain the association inside the S115 groups? Second, could **two common magnitude cuts anywhere** account for the entire order effect in this synthetic response? S113 pooled comparisons within fixed thirds. Here we test each third separately, which allows the two hypothetical cuts to lie elsewhere.

Use the exact S115 scores, training draws 0–11 for anchors and held draws 12–23 for reporting. These 24 held paths of 30 events have two placements each. Condition I in S99 uses independent signed delays uniform on [−5,5] ms. Independent nuisance streams and shared placements are preserved. The archive and prior pooled results are known. These are follow-up diagnostics, not an independent confirmation. Grouping during S102 training was extra information for H. Retain S102, S112, S114, S115, W2 and C134 holds. No new inference, field data, external assessments, threshold tuning or changes to any projection. Lock plan and scorer before measuring these contrasts.

## A fixed rank audit

Read only H (primary matched WhAM block 10), B (unmatched), D (codec), T (interval) and the paired four-band U from the S112 archive. Check all source pins and coverage. Reconstruct the S115 all-pair average A and other-placement same-group average W on exactly the held draws. Keep labels, masks, pair denominators and scores fixed under every substitution. Match the S115 table for the original proxy. No reassignment based on truth.

For signed synthetic delay y use three event coordinates, independently per recording and placement where relevant.

* U is the absolute distance of the acoustic midrank from 15.5.
* R uses the same operation on the true signed delay ranks.
* M is the physical magnitude |y|.

For each pair use the sign of the coordinate difference, with ties zero. Multiply by the sign of the score difference. Compute signed averages under U, R and M, equally weighting placements and paths as in S115. A uses all pairs. W uses the frozen S115 anchors fitted on the training half and selects pairs sharing a label at the other placement. Summarize per draw and overall. Also count how often the proxy signs agree, oppose or differ through a tie, keeping both-zero in agreement.

For each substitution U→R, R→M and U→M report the weighted mean absolute difference of the two coordinate signs. It equals twice the weighted rate of reversals plus the rate of one-sided ties. It bounds the absolute change of the corresponding score average without an error independence assumption. The signed changes add exactly. The three bounds need not add. The U→R difference measures the cost of using acoustic order. R→M measures the cost of folding signed ranks around a sample center, including the loss of metric distances. It is not pure acoustic noise. Report whether the direct U→M bound alone certifies the sign of held H W, and whether the observed direction agrees in all 12 draws. No reuse of the S115 simulation threshold on oracle values.

## Rank-only benchmark

For independent, identically distributed continuous signed inputs symmetric about zero, take one-based signed ranks i < j among n. Compute the conditional probability that the magnitude at j exceeds that at i. With r = n+1−j it is the probability of at least r successes in i+r−1 independent fair trials. Check against a separate order-statistic calculation using a Beta(i,r) tail. Verify the optimal prediction using signed ranks alone is the sign of i+j−n−1, with indifference at zero. Tabulate the expected signed agreement, its one-minus loss and optimal accuracy counting predicted ties as one half, for n = 6, 12, 30, 60, 120. Use all unordered pairs. For n = 30 compare with the held all-pair R→M loss only. Do not apply this unconditional expectation to score-selected W pairs. Check by exhaustive enumeration of magnitude-sorted sign strings through n = 9.

## Two common unknown cuts

Consider a sharp null. Conditional on sign and on membership in one of at most three contiguous magnitude intervals separated by two common fixed thresholds, permuting magnitudes inside the same recording, sign and interval leaves the projected measurements and eligibility unchanged. The thresholds may be anywhere and the response levels can depend on sign and nuisance. The same thresholds must work across signs, recordings and events. This tests sufficiency of such intervals, not whether a discrete component can coexist with other magnitude dependence.

Divide the **evaluation** range 0–5000 µs into three equal thirds, including the lower endpoint and assigning 5000 to the upper third. These diagnostic intervals do not define the hypothetical levels. At least one open third has no threshold in its interior if only two cuts exist. Values exactly at third boundaries would complicate this argument. Require none. Magnitudes are independent and uniform conditional on signs and third memberships for the generator. Under the null at least one entire third therefore permits a within-record, within-sign permutation test. Reject the composite null only if **every** third rejects. The maximum of their three valid marginal test probabilities controls this intersection decision for the stated null without assuming independence. The development history still prevents a confirmatory interpretation.

Keep this test separate from W. Use all same-sign pairs in each third, **without** predicted group selection. Within a recording, award +1 for a higher score at the larger magnitude at both placements, −1 for lower at both and zero otherwise, including any ties. Average over eligible pairs, pooling both signs within each recording, then equally over the 24 recordings. Keep a recording with no pairs at zero and report availability. Require ≥18 recordings with eligible pairs per third. Do not estimate cut positions or orient any subset adaptively.

Use 8,191 random assignments within each recording, sign and third, common across placements and arms. For each held path in zero-based global order p = 24,…,47 generate (8191,30) raw PCG64 keys in row-major order with seed (261231116,p). Require no within-row key ties. Order in each group defines a uniform reassignment of the group's magnitudes. Compare absolute aggregate effects by upper tail allowing 10⁻¹² and add one to numerator and denominator. Only H has a primary decision. Require max p ≤0.0125, a common nonzero effect sign across thirds, sufficient coverage and successful controls. Use the same calculations descriptively for B,D,T. Require T to fail the conjunction.

Fixtures on the same evaluation coordinates, with identical scores at both placements, are M (physical magnitude), K (three levels cut at 1250 and 3750 µs) and V (four levels cut at the centers of each diagnostic third). M and V must pass the conjunction. K must have exactly zero middle effect with p = 1 and fail. The four-level counterexample prevents interpreting success as evidence of continuity.

## Integrity and stopping

Before scoring verify rank, tie, cut, triangle bound, placement and algebra fixtures. Run one score and a separate audit regenerating original paths, independently computing ranks, masks, pair counts, order-statistic probabilities, actual reassignments and decisions. Require exact counts and gates, agreement to 10⁻⁸ otherwise. Stop interpretation on control, coverage, numerical, input or verification failure. Replay the extracted compact archive. Budget 45 CPU minutes and 128 MiB additional retained disk. No new archived data or changes to the discovery rule.
