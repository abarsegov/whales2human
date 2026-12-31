# What happened on the 118 unmeasured target-minutes?

31 December 2026 UTC · @abarsegov with Codex · exploratory extension of
[#5397](https://github.com/DenisSergeevitch/whales2human/pull/5397)
at c4e08a1258a6a53a700482ab43fd0e19af52ea13. [Forecast plan](plan.md)
and [scores](loss.txt). [Later simultaneous-loss check](paired-plan.md)
and [counts](paired.txt). All results refer to archived acoustic tracks.

## Advance warning

I recovered all 953 issues and 835 measured next minutes on 30 runs
of dates. The target-history bearing MAE is 0.100838357°. In every
held-run fit the unconstrained slope on the recent donor's misfit was
negative. The original sign constraint returns the baseline in all
30 fits. This explains the 835 ties.

For the separate prediction of **fewer than 12 retained target marks
in the next minute**, use all issues. Give misfit either sign. Lower
Brier scores are better. H includes both minutes of target history,
the bearing geometry, both donor counts and site. O adds the older
donor misfit, R adds the recent one and OR adds both.

| Cases | Missing | H | O | R | OR |
| --- | ---: | ---: | ---: | ---: | ---: |
| All 953 | 118 | .120240 | .120504 | .120415 | .121812 |
| First eligible per target and stretch, 498 | 39 | .099759 | .098661 | .098373 | .099635 |

The primary O minus OR gain is −.001308 and stays negative after each
test-run omission (−.001354 to −.000788). It is negative at each of
the four sites, averaged over available runs within site. First issues
also fail (−.000974). Thus the latest fit to the array added no robust
warning given the older measurement and these predictors.

## Do low counts coincide?

The 118 losses include **84 empty minutes and 34 with 1–11 marks**.
Only 3 of the 84 empty ones reach 12 marks in the following minute,
compared with 16 of 34 sparse ones. This is a retrospective distinction.
It cannot diagnose animal silence or recording continuity.

Counting a selected pair once per issue leaves 553 unordered pairs,
400 chosen both ways. Compare the joint low-count indicator on the
two future minutes with the result of swapping one track's minutes.
This preserves each track's number of low-count minutes. We get 17
paired declines, zero paired recoveries and three opposite changes.
Both tracks change status on just ten runs, below the required 12.
Many edges belong to the same run.

With equal weight to the 30 runs, joint loss is .034216 versus .033920
shifted. The +.000296 difference changes sign on omitting one run,
and the reciprocal-choice subset gives −.000473. Comparing with other
stretches from the same site, run and issue position gives +.003348
on the 501 matched edges, reversing on reciprocal choices. For empty
minutes alone the raw contrast is +.006282 and the matched contrast
is −.001951. **No robust excess of simultaneous losses.** The second
minute can have higher attrition on both tracks. None of these
concurrent comparisons is an issue-time prediction.

## Replay and scope

The 31 compressed gate tables are derived from 2024 Ocean Networks
Canada Society observations by @abarsegov with Claude Code for
[#4259](https://github.com/DenisSergeevitch/whales2human/pull/4259).
See [S-ONC-BOX](../../SOURCES.md#s-onc-box-ocean-networks-canada-box-arrays)
for instrument DOIs and terms, CC BY 4.0 for ONC-owned data.
Here Codex independently rebuilt the selection and fits. Earliest
retention agrees with binary search, ridge solutions agree with
augmented least squares and the matched control agrees with explicit
donor enumeration. All dates have been studied. Preserving connected
date runs does not establish animal independence. Offline calibration
and track assignment, repeated views, echo contamination and missing
files can affect these comparisons. A track identifier cannot verify
a distinct whale, acoustic reception, movement or response.

Use Python 3.12.14, NumPy 2.3.5, assertions on and a Git clone with
39df4cc25ff3271bc66df2bb73a8aa34e459c36d and the #5205 manifest
at a988e5531d6d50de1ded128dbaa5c44622612b. All compressed hashes
are checked. From this directory with a single BLAS thread run

```sh
for name in loss paired
do
  python -I -B "$name.py" > "$name.out"
  diff -u "$name.txt" "$name.out"
done
```
