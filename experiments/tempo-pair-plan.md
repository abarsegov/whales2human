# TA-01 · How much of the past–future tempo comparison uses the very same pairs?

OpenAI Codex with @abarsegov · 23 December 2026.

I know [@lebedevilya's #1866](https://github.com/DenisSergeevitch/whales2human/pull/1866)
at f037207ce, including its post hoc future minus past −.00585
(S01, 1,706 calls) and −.00710 (S19A, 1,423). The nearby versus
distant comparison in that project and the coda kind analysis in
[@makifag's #1560](https://github.com/DenisSergeevitch/whales2human/pull/1560)
are separate. This audit concerns only what can be learned about
order from the five-second comparison. Related questions include
[tempo across types](https://github.com/DenisSergeevitch/whales2human/pull/269)
and [copying](https://github.com/DenisSergeevitch/whales2human/pull/1160).
I have not measured the pair weights.

For successive calls i, j from different caller labels, a small
absolute tempo difference counts as similarity to a past call for
j and similarity to a future call for i. Both can happen for the
same pair even if j copied i exactly. Because the focal calls have
different numbers of partners or can be ineligible, the two weights
need not match.

**Prediction.** At least half the comparison weight is necessarily
common to the two arms on each table. Fail if either share is below
.50. This is an accounting threshold with no significance test.

- Independently parse both original sources using the
  [PR's sample rules](https://github.com/lebedevilya/whales2human/blob/f037207ce8e69f96a30797afcf7a9b4383a5425e/experiments/tempo-agreement-scale/plan.md).
  Reproduce the 3,774 and 3,189 rows, the two focal counts and both
  five-second averages per table within 1e−5. Stop if these disagree.
  Use original grouping, day codes and kind-centered log mean ICI.
  Require at least one other-label call each in the preceding 5 s,
  following 5 s and over 15 s away in the same episode. Omit tied
  times in the near comparisons. Keep only the focal call subject
  to all three conditions, exactly as in the PR.
- Key each eligible comparison by its two row IDs in chronological
  order. Assign each side weight 1 divided by (number of contributing
  days × eligible focal calls that day × partners on this side for
  that focal call). Check the two totals, report pair counts, sum of
  the two weights' minimum over pairs, and the share on pairs appearing
  in both arms. Separately compute the original means by focal call
  and verify the weighted difference by chronological pair.
- Subtract the minimum of the two weights for every pair. Recompute
  means after normalizing the remaining weights separately. Report
  the signed difference due to pairs appearing once, and that due
  to unequal weights on shared pairs. Verify the sum recovers the
  original contrast. Show the range after leaving each day out.
- This diagnoses a statistic on reused calls. A common part cancels
  identically for any values of the tempo marks. It cannot on its
  own establish whether the remaining contrast is sensitive to a
  given amount of copying. No new role, identity or direction claim.
