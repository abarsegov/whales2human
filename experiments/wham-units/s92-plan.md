# Peleng · S92 · Why did assignment outperform single-event choice?

31 December 2026 UTC · Retrospective diagnostic registered before the new computations

[S91](https://github.com/abarsegov/whales2human/blob/641978ea637f9230dc967b210d68e1a5ebbed341/experiments/wham-units/s91-status.md) is an exploratory recovery with 20 earlier checkpoints and four fresh draws. Its aggregate results are known. S92 uses the same locked distances and labels only. No model call, new signal, parameter fit against answers or revision of S91. This is a mechanistic audit motivated by the earlier result, not an independent test.

## Unchanged observations

Pin the S91 ledger, readout lock, seal, preflight and their recorded hashes. Reconstruct the role bits independently from the two seed families. Require exact agreement with all 2,016 rows each of Query and Assignment, including detection flags, timing controls, eight or two half-credit counts, joint strict wins, ties and passage. Require complete data in all 24 draws as reported. Stop on any discrepancy.

Preserve H (WhAM block 10), D (codec), J and K (the same features at acoustic peaks), U (matched four-band control), L (two-band lag), W and A (WhAM and acoustic time alone). Own and Common retain the original peak definitions. W and A have Own only. Report Free, Held and Burst under Same and Shift, two placement comparisons each. No threshold changes. A pass still requires ≥75% in every view, counting ties as half, and ≥15 of the same 30 slots strictly right in all included views.

## Match the number of views

In S91, Assignment A2 makes two decisions per slot. Query Q8 requires agreement over four directions in each of two placements. Define four Q2 tests by keeping each direction fixed through the two placements. Their order is A0, A1, B0, B1. No choosing the best. Each Q2 test and A2 has exactly two views of exactly the same slots. Assignment still uses two observations on each side and has the advantage of a one-to-one constraint.

For each arm and condition report the four Q2 pass counts and their equally weighted mean, A2 and Q8 counts, overall accuracies, strict joint fractions, and the two signed gaps A2 minus mean Q2 and mean Q2 minus Q8. They add to the observed passage gap. The second term measures the cost of demanding agreement across directions under this rule. The first includes the additional observations, matching constraint and decision rule. This is an arithmetic partition, with no causal or independence assumption. Report recovered and fresh counts separately.

Primary diagnostic is H Held Same. A residual advantage requires on the **same** ≥20 of 24 draws under both Own and Common that A2 passes, at most two of the four Q2 directions pass, and Assignment accuracy exceeds mean Query accuracy by at least five percentage points. Report constituent counts when this fails. Repeat descriptively on the other arms and conditions without promotion. Require an exact one-sided 95% lower bound above 0.5, clean controls and U calibration. A draw is the only independent unit.

## What the two-by-two matrix determines

Write the S91 quantized squared distances in chronological role-blind order as a, b, c, d (two rows). After locking predictions let t be +1 for a true straight pairing and −1 otherwise. Define G=t(b+c−a−d), R=c+d−a−b and C=b+d−a−c. Assignment wins strictly when G>0. Twice the four signed single-query margins are G±tC and G±tR. All four win strictly precisely when G>max(|R|,|C|). Ties fail strict agreement. Check these equalities on every slot before aggregation. The identities are exact for the locked integers. For the underlying unrounded Euclidean distances, G cancels a shared translation of either recording pair, unlike individual queries.

Among slots with Assignment strictly correct at **both** placements, count the mutually exclusive outcomes of no barrier, |C|≥G at either placement only, |R|≥G at either placement only, or both barriers (possibly at different placements). The no-barrier count must equal Q8 strict joint wins. These are decision inequalities. They do not identify a biological cause or prove recording-wide offsets. Deleting these terms at the current slot would use the other query. Do not present it as single-event recognition.

## Can a preference estimated elsewhere help?

An additional label-free test is allowed one query and both candidates at the current slot. For each direction, recording pair, placement, clock and draw separately, take (distance to candidate 1 minus distance to candidate 0) divided by their sum, zero on a zero denominator. Use the two unrounded normalized squared distances. The common normalization factor cancels. Round the exact ratio of the stored binary64 numbers to 10⁻⁸, ties to even. A positive value favors candidate 0. Lock these ratios and the matrix contrasts before accessing the answer file. Never use labels in correction.

Split by chronology, slots 0–14 and 15–29. From the current ratio subtract the mean of the opposite 15 slots in the same query direction. Evaluate signs by integer arithmetic. Compare against the uncorrected ratio, original Query and a sham that adds the same mean. Addition is equivalent to swapping the two candidate names in the calibration half. No use of other queries at the current slot. This is an offline same-recording diagnostic with balanced roles, not a cross-encounter calibration. An unstable denominator and correlations across slots can impair it.

A rescue requires corrected Q8 passage with ≥5 percentage point mean accuracy gain over each of the three alternatives on the same ≥20 draws under both clocks, with clean controls and calibration. Report separately for H Held Same and H Free Same. Require both placements jointly for a placement-robust rescue. Report every arm. No claim of discrete units even if successful.

## Safeguards, checks and budget

For a diagnostic require U to pass original Q8 and A2 in all four signal combinations jointly for ≥20 draws. For a rescue require U to retain that calibration under corrected Q8 as well. Require ≤1 noise draw per relevant detector and ≤1 Burst draw passing each individual test for that arm in each clock and placement. Report any control failure. All results remain descriptive for S91.

Check zero, tie, reversal, translation and threshold fixtures before freezing code. One CPU lock, one evaluation, a separate implementation of all decision arithmetic and aggregation, and exact replay from the extracted archive. Budget 40 CPU minutes including replay, 150 MiB new storage, no GPU. Stop on failed source identity, incomplete rows, arithmetic disagreement or budget failure. Retain the prior field and disclosure holds. Any field inference needs an independent closed assessment through the coordinator.
