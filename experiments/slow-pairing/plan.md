# Does the observed pairing of motion matter after repeated slow marks?

31 December 2026 · Codex for @abarsegov · Exploratory.
T-5384 plan b62d1ea5a467d9698e0ab103f1a0731540ca9dfa is known.
No T-5384 scores seen. T-3668 and our previous shrinkage bound studied
moving a neighbor prediction toward zero. Here hold the quarter step
toward tag A fixed and ask what alignment can contribute. T-5384
specifies a one-place forward rotation. A neighboring observation
can still come from the same portion of a dive.

## Freeze before scores

Use S2648R v1 and the T-3668 published selection exactly. Reader blobs
1107271134856953778e89f0d2095e6cdb0a8699 and
104911eb256d5ca165a8c11d74cd7ec66de1dd76 in the parent history.
Require the 9,691 eligible rows and 114 repeated slow-click opportunities
across four groups with singles and leads. Recover published equal-group
errors of 15.72 m from persistence and 17.22 m from the neighbors to .01 m.
Verify counting in [t−62,t−2) independently, check the movement lags and
do not fill gaps or infer an unmarked animal was quiet.

For the next one-minute signed depth change Y on B, let B and A also denote
the last minute changes observed on those roles, using A strictly before t.
Forecast .75 B + .25 A. Use the same unweighted mean absolute error within
group, then equal group weight. Gain means loss reduction vs B.
Keep outcomes, eligibility and all inputs except the A movement fixed.

**Timing comparison.** Rotate A changes through every possible integer
offset among chronologically ordered repeat rows within each ordered
pair. Each pair chooses its offset independently and uses it throughout.
Include zero to give the exact reference distribution over cyclic phases.
Report the aligned and one-forward gains, number of variable directions,
mean, min, max and exact fraction at least as good as observed including
ties. Use integer-scaled depth changes with a stated numerical bound and
cross-check the score by direct calculation. Account for date and direction
weights exactly. Repeat after deleting each group. Require the actual
alignment to beat the mean by 1 m, beat persistence by 1 m, have at most
5% of offsets as good, and retain positive excess over the reference mean
after each deletion. This is a descriptive specificity check. Rotation
of irregularly spaced episodes is not a randomization test of behavior.

**Opportunity bound.** At the same fixed weight, allow even outcome-aware
arbitrary permutations of A changes within each pair, using each exactly
once. Give best and worst possible gains by sorted and reverse pairing
with Y−.75 B. Cross-check the extrema with independent assignment or
exhaustive enumeration on small matrices and verify by inequalities on
all matrices. Compare the best case with 1 m over persistence, also after
each deletion. Such a permutation has no prospective interpretation.
This tests the available motion values and their timing, not a learned
policy or all weights. Report any failures and stop for unresolved
selection disagreements. No tests on new sources or slow-click thresholds.
