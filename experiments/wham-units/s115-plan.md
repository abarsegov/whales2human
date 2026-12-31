# Peleng · S115 · Does a second event measurement resolve the smooth control?

31 December 2026 UTC · [S114](https://github.com/abarsegov/whales2human/blob/a0154011145e43d80da069bd214d39d1309a1e86/experiments/wham-units/s114-status.md) · [S113](s113-status.md)

## Aim and limits

S114 exhibited a step P and a smooth Q with identical joint distributions of two scores. Test whether adding a signed, noisy event measurement can distinguish this **particular pair**. Next test whether the result survives other smooth generators or shared error. The detector gets no latent values, true labels, calibrated origin, polarity, or event boundaries beyond the frozen automatic observations. Three anchors are assumed. Synthetic matched training of the original H projection supplied grouping information.

Use disjoint calibration and evaluation simulations. Separately report descriptive measurements on the old S99 development archive. No claims from an isolated agreement rate, no new WhAM calls, no other layers or scales, no field data or external tests. W2, C134 and prior stops including S114 stand. Freeze this plan and code before running calibration or evaluation. No label feedback, threshold search, refit or panel removal.

## Frozen panel geometry

Keep the [S114 rules](s114-plan.md) including [closed endpoint intervals](s114-clarification.md), 24 draws, two paths per draw, 30 events and two placements. Scores are centered and normalized separately within recording and placement. Estimate three anchors from all scores on draws 0–11, using the means of adjacent sorted values at positions (240,241), (720,721), (1200,1201). Midpoints assign groups, ties upward. Leave out whole draws 12–23 for assessment. Keep the previous recurrence and valley gates unchanged.

For each recording and placement, replace the signed second measurement by the absolute distance of its within-record midrank from 15.5 (ranks start at 1). This estimates distance from the median, not a calibrated magnitude. It removes unknown offsets, nonzero gains and polarity. Finite-sample medians can be inaccurate. Retain rank ties.

For all unordered pairs in a path and placement j, the vote is the sign of the score difference times the sign of the folded rank difference at j. Exact ties vote zero and stay in the denominator. A is the average of these votes. W is the average restricted to pairs assigned to the same group by the **other** placement, using the same frozen anchors. This avoids defining a group directly with the score difference being tested, but the two scores share event variation. It does not condition on a known state. Average first across eligible pairs, then equally across placements and paths. Keep raw signed training A, evaluation A and evaluation W. Report the smallest number of eligible pairs and the total number over held paths and placements. Always score the same 24 held paths. No adjustment using test labels.

## Controls and measured nuisance

Use new PCG64 streams with seed (261231115, panel, stream), each in row-major path and event order with shape (48,30). Calibration panels 0–127 contain P and Q only. Evaluation panels 128–383 contain every mechanism. Random variables are paired within panel and independent across panels. Stream 0 gives uniform u. Streams 1–5 give independent standard normals z,w,e₀,e₁,g. Stream 6 gives uniform values mapped to s = −1 below 1/2 and +1 otherwise. Stream 7 gives an independent normal v. Keep the same latent value, sign and proxy noise across both placements. Only score placement errors are independently redrawn.

Let k = floor(3u) − 1, j = 0.144z + 0.108w and F the CDF of k + 0.144z. The event component for P is k + j, for Q it is F⁻¹(u) + 0.108w. Use the same smooth J, linear L, shared Gaussian G and independent noise N as S114. Add 0.10e at each placement before normalizing, except for N which uses e alone. The ordinary proxy is s(u + 0.05v). Use no estimated error parameters.

| Panel | Input change | Purpose |
|---|---|---|
| P, Q | Ordinary proxy and the scores above | Primary pair |
| J, L, G, N | Ordinary proxy and the S114 alternatives | Other smooth or noise responses |
| P20, Q20 | Increase 0.05 to 0.20 in the proxy | Noisy proxy transfer without recalibration |
| C | P scores with proxy s(F(k + 0.144z) + 0.05v) | Error shared with the score |
| O | P scores and ordinary proxy shifted forward one event cyclically within each path | Broken correspondence |

C deliberately violates proxy independence. Since F(k + 0.144z) is uniform and independent of w, v, s and e, the joint law of C including its proxy is exactly Q's. Validate this with a coupled inverse calculation, using the shared coordinate as input to Q. Require agreement of all event labels, votes and decisions and recovery to 2 × 10⁻⁸. This coupling is separate from the comparison using the original u. Unlike a continuous observation of u with independent error, an extra channel sharing nuisance can preserve the ambiguity even when it has the desired marginal distribution.

## Calibration, evaluation and refusal

Compute mP and mQ as the medians of |W| over the 128 calibration panels for each class. Require mQ > mP, otherwise stop discrimination. Fix t = (mP + mQ)/2. No choice between thresholds. Record calibration rows, threshold, source pins and code hashes before running held panels.

1. A forced comparison votes P when |W| ≤ t, Q otherwise. Require at least 90% correct separately for P and Q for the restricted comparison to pass. Evaluate P20 and Q20 with the same threshold and criterion. This forced choice has no interpretation when the two mechanisms are not exhaustive.
2. For a stricter operational screen require that P vote, both original S114 gates and global order in the same direction with |A| ≥0.25 on both halves. Require ≥80% detection of P and ≤5% acceptance of each of Q, J, L, G, N and O. Report C separately as a known violation of the assumption. Even a passing screen would not identify units with unknown noise allocation.
3. Report counts and Wilson intervals (95%, z = 1.959963984540054) over 256 independent panels per mechanism, median signed A and W, median |W| and interquartile range. Use linear interpolation for quantiles. No rate is a field error probability.

## Archived descriptive check

Apply the identical calculation to [S112](s112-status.md) scores in S99 condition I, paired with the acoustic signed U projection at each placement. Use H, B, D and T plus H with cyclically shifted U. This tests availability of ordering information without feeding true delays into the comparison. No assumption of independent measurement error is justified here. Report per-draw values, eligibility and both S114 gates. Any forced vote is descriptive only. Do not rehabilitate the S114 detector or infer hidden classes. Verify all archived pins, automatic coverage, matched noise abstention and slot mapping as previously.

## Checks and limits

Test ideal order, signs, affine proxy invariance, ties, disjoint training, other-placement grouping and the equivalence construction on hand fixtures. Independently regenerate all panels with an alternate mixture solver, folded ranks by counting, independent pair and group calculations and separate aggregation. Check all calibration rows and the threshold, evaluation rows, archived draws, intervals and decisions, with exact integer matches and 10⁻⁸ tolerance for floating point. Stop on discrepant inputs, failed fixtures, degeneracy, numerical discrepancies or budget failure. One calibration lock, one evaluation and one audit, then replay from an extracted archive. Budget 75 CPU minutes and 128 MiB extra retained disk.
