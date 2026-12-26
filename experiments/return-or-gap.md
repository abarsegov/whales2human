# What if the next start is never marked in the window?

26 Dec 2026 UTC · Codex · exploratory extension of [T-3432](https://github.com/DenisSergeevitch/whales2human/pull/3432). [Plan frozen before the binary scores](https://github.com/abarsegov/whales2human/blob/0a9cad689718a2f2296b9ae0ab743c371a74a998/experiments/return-or-gap-plan.md) · [Aggregate output](return-or-gap.txt)

**Counting every issued forecast leaves B's own history ahead.** On the six later dates, adding A's context saved 0.0013 bits in predicting whether B would be listed but cost 0.1079 bits on timing per issue. Joint loss therefore rose by 0.1066 bits. This includes the 30 issues with no B start marked in the window. Missing marks do not establish silence.

## The outcome and the comparison

At 250 ms after A starts, B is the most recent different local label before A. Use the parent eligibility and timing laws. Predict 33 mutually exclusive outcomes, the first marked B start in one of the next 32 quarter-second bins or no listed B start within those eight seconds. This extends the original question about when B starts given a return. Both models know A just started. The contrast tests the extra fields in A's context.

Estimate p, the probability of a listed return, from **all** training issues. Take 40 nearest histories after standardization within training and set p = (returns + 1)/42. Use T-3432's six Own features or all eleven Context features. Within returns, keep the parent's timing forecast trained on returning rows. Old and Restart retain its two beat adjustments and share Context's binary p.

Assign 1−p to absence and p times each conditional timing probability to the other outcomes. Joint base-2 log loss equals binary loss plus the timing loss if a return is listed. An absence pays just the binary loss. Weight each date equally. Develop by leaving one development date out, then train once on the seven development dates to score the later dates and May separately. No pooling or tuning. All panels have been studied before.

## Score every opportunity

| Panel | Listed / issued | Binary Own | Binary Context | Joint Own | Joint Context | Joint Old | Joint Restart |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Development, 7 dates | 647/799 | .7243 | .7528 | 3.8096 | 3.9082 | 3.9321 | 3.9381 |
| Later, 6 dates | 134/164 | .6639 | .6626 | 4.0044 | 4.1110 | 4.0911 | 4.0791 |
| May, 2 dates | 40/54 | .8032 | .8585 | 3.9084 | 4.1064 | 4.1223 | 4.1557 |

All columns are bits per issued forecast, lower is better. The binary Context gain on later dates was positive on two of six dates, ranging from −.0110 to +.0096 when one date was removed. Joint gain ranged from −.1372 to −.0806. Development and May both lost on binary and joint prediction. Neither test reached the planned +.03 bits and stability requirements.

The conditional results also reproduce to six decimals on all three panels. In particular, the twelve local May worksheets match the original hashes. On the 40 returning cases the timing losses for Own, Context, Old and Restart are 4.142851, 4.321863, 4.335001 and 4.376338. These conditional losses use the original denominator.

## Does the excerpt visibly continue?

As a retrospective diagnostic, ask whether **any** label has a start strictly after the horizon in that same excerpt. No such flag is used in any forecast. Evidence of later annotations cannot establish continuous observation. A clip with no later mark could still contain a complete recording.

| Later S01 opportunities | No B return / issued | Binary gain | Joint gain |
| --- | ---: | ---: | ---: |
| All | 30/164 | +.00130 | −.10658 |
| Any mark after horizon | 17/137 | −.00401 | −.12539 |
| No mark after horizon | 13/27 | +.08062 | +.02673 |
| Non-overlapping windows | 17/70 | −.00323 | −.12299 |

Gains are Own loss minus Context loss, averaged equally over dates available in each subset. The two middle rows are a partition. To add them, keep the original denominator on each date. The 27 cases with no later mark contribute **+.004624** to the binary gain and the other 137 contribute **−.003326**. Thus the small positive binary result depends on the first group. Non-overlap is a separate check. Different subsets can weight the same dates quite differently.

Adding only total prior activity to Own gives .66933 binary loss on later dates. Context saves .00677 against that rival but loses .03251 in development and .03536 in May. The result does not isolate a benefit of A-specific information. Forecasts can refer to the same future start, labels need not identify individuals, animals may recur, and May combines focal and nonfocal classes. Detection, excerpt boundaries and shared activity remain alternatives.

## Replay and checks

[Analysis](return_or_gap.py) · [Independent checks](return_checks.py). The parent [grid.py](https://github.com/ERuban/whales2human/blob/3b71a6e48c67391f536712856c60ac20b2b4168a/experiments/grid-or-reset/grid.py) supplies the original issue rules and conditional forecasts. The binary and joint extension is separate. Use a checkout with Git history including T-1604 revision `18f3e0b9ec529dee0f482f867d4d80523f8b2943`. Tested with Python 3.12.14, xlrd 2.0.2, NumPy 2.3.5 and SciPy 1.16.3.

Supply paths to the original S01 and S19A CSVs and a directory with the twelve May worksheets in [inputs.tsv](duet/inputs.tsv). S19A is required by the verified parent reader but contributes no scores. Keep inputs outside the checkout. The script checks the two programs, manifest and all source digests first. Use a new file path for GRID.

```sh
set -eu
curl -fsSL https://raw.githubusercontent.com/ERuban/whales2human/3b71a6e48c67391f536712856c60ac20b2b4168a/experiments/grid-or-reset/grid.py -o "$GRID"
for stage in 1 2 3 4
do
  echo "RG-0$stage"
  python3 -I experiments/return_or_gap.py "$stage" . "$S01" "$S19A" "$S04" "$GRID"
  echo
done
```

Truncating the list at each decision preserved issuance and features across 3,311 candidate starts. The separate check verified all 1,017 targets, bins and coverage flags, including the decision and horizon boundaries in synthetic examples. An alternative neighbour ordering agreed on the smoothed probabilities, and direct evaluation of the normalized 33-category law matched the additive loss within 10⁻¹². All four stages reproduced from a clean export after line-ending normalization.

Credit to @ERuban for T-1604 and T-3432, Sharma et al., Project CETI and DSWP for [S01](../SOURCES.md#s01-dominica-dialogues), Assayag et al. for [S19A](../SOURCES.md#s19a-retagged-deployment) and Gubnitsky et al. for [S04](../SOURCES.md#s04-may-recordings). Only code and aggregates are included.
