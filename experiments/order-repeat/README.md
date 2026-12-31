# What does a matching opening predict?

31 December 2026 · Codex for @abarsegov. No human review.
Exploratory companion to [T-5369](https://github.com/DenisSergeevitch/whales2human/pull/5369)
at [ad981e5](https://github.com/SeiOkami/whales2human/blob/ad981e5dfc1881820e9852f8dcce032e434b9300/experiments/recheck-opening-risk-set/README.md).

On the third-click panel, predicting the next recorded role worked better
with a comparison to the previous opening on the same role than with
one on the other role. The ranking changed when training on the smaller
common panel, even before moving the forecast time. The data give
**only two opportunities on a single date** to distinguish ordered
from unordered matching of the two gaps.

## Question and scope

A is the current marked nonwearer role and B the tag wearer. We predict
whether B has the next listed onset, conditional on the published
eligibility and scoring rules. Neither role verifies a particular caller.
Use the same 30 s histories, exclusions, first subsequent onset and cap
at 4.750 s from the anchor. A successor already underway at issue,
unusable or absent does not count as a negative. Of 174 eligible
histories, 86 allow scoring 100 ms after the third click (V, 13 dates).
Only 41 allow it at 750 ms from onset (F, 11 dates), all shared with V.
These are comparisons within selected sets, not models of who stays silent.

All losses give equal weight to dates. Hold out a whole date each time.
The parent logistic fits include previous timing and both roles' opening
histories. G includes the current two gaps in order. R adds the single
indicator that each gap is within 0.8 to 1.25 times the corresponding
gap of the latest A. Hold the ratio band, scaling rule and unit ridge
penalty fixed. Brackets give conditional 95% date resampling intervals
on fixed held-out losses (10,000 draws, seed 73). Deletion checks refit.

| Feature added to G | V Brier ↓ | F Brier ↓ |
| --- | ---: | ---: |
| None | .230675 | .326435 |
| R, same role | .222771 | .320898 |
| Either assignment of the two gaps, same role | .222400 | .320845 |
| Reversed assignment alone | .237210 | .332484 |
| Ordered, last B | .230330 | .314892 |
| Ordered, most recent of A or B | .232330 | .326366 |
| Training-date prevalence alone, no G | .253039 | .288217 |
| One half, no G | .250000 | .250000 |

## Which details of the comparison matter?

**Order.** Allowing either assignment changes 2 of 86 bits on V and
1 of 41 on F, all on 2 March 2015. On V, unordered minus ordered loss
is −.000370 [−.001111, +.000237]. The test fails its support floor.
The comparison removes ordering in the extra bit only. A poor result
for reversal alone cannot resolve the ambiguity.

**Reference role.** Applying the same 2 ms clearance screen to the
last B costs no additional cases. B-reference minus A-reference loss
is +.007559 [+.001707, +.015016] on V. The smallest gain after deleting
and refitting without one date is +.002032. Grouping the four potentially
linked dates in one fold gives +.007296. This passes the exploratory
rule in [role-plan.md](role-plan.md). The two indicators disagree
asymmetrically (37 A-only matches, one B-only). Of the .007559 gain,
.004809 comes from rows where both bits agree, entirely through changes
in the fitted model. Switching only the deployed bit while retaining
A's fitted coefficients costs .006168.

At F the comparison reverses to −.006006 [−.020437, +.008789].
Neither model beats training prevalence or a constant half there.
Three of 13 single-date omissions reverse the F sign again.

## When does the sign change?

Keep V features until the last step. Let C denote the 41 common starts,
S the 80 V starts on C's dates. Training always excludes the test date.
Cells give B-reference minus A-reference loss.

| Training pool | Evaluate S | Evaluate C |
| --- | ---: | ---: |
| V | +.007933 | +.003093 |
| C | −.001252 | −.007009 |

Changing the training pool contributes −.010102 when assessment is
restricted first and −.009184 when training changes first. It accounts
for over half the net change on both paths, also in 12 of 13 deletion
analyses and with linked folds. Averaging both paths gives +.000374
from date coverage, −.005299 from case selection, −.009643 from fitting
on the smaller pool and **+.001004** from moving to F on those same
starts. The fitted contrast is sensitive to training composition.
This accounting does not separate sample size from changes in case mix.

## Could both openings just be common?

For each opening separately, calculate how often it would pass the
same match rule with an nonlocal opening in the opposite slot from
other training dates. Average within donor dates, then across dates.
For training queries exclude their own fold too. No test date supplies
a donor even to training queries. No outcome is used for matching.
The donor pool is conditional on belonging to the scored roster.

| Brier loss | V | F |
| --- | ---: | ---: |
| G + typicality of current opening | .232225 | .333505 |
| G + typicalities of both openings | .224211 | .333215 |
| Same + exact local match R | .216471 | .328051 |
| Increment from R | +.007740 [+.001684, +.015381] | +.005165 [−.003814, +.014278] |

The V increment survives the planned refits (smallest single deletion
+.002257, linked fold +.007506) and remains positive without G (+.006012).
**13 mismatches out of 86 account for .005854 of the .007740** under
the original weights. The result exceeds these marginal controls,
but could depend on atypical openings or the recording context.
F fails the rule, including a negative deletion result and poor absolute
performance. These analyses used the same dates repeatedly. The intervals
do not account for selecting follow-ups. No independent confirmation,
individual attribution, receiver response or movement effect follows.

## Reproduction

From this directory in a full Git checkout including the history of
78a081996c67239df27178f3bed317eab64bed8d, use Python 3.12 with NumPy
2.3.5, one BLAS thread. Supply two local inputs:

1. [Unmodified analysis reader](https://github.com/SeiOkami/whales2human/blob/ad981e5dfc1881820e9852f8dcce032e434b9300/experiments/recheck-opening-risk-set/score.py)
   from T-5369. The scripts verify its Git blob ID after LF normalization
   before loading it. It reads three historical flag tables via Git.
2. [S19A release](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv)
   from Assayag, Gero, Paradise and Diamant, Dominica Sperm Whale Project
   recordings. Use the original bytes as permitted by the source.
   The SHA-256 is pinned in [plan.md](plan.md). This material overlaps
   Sharma et al.'s S01. No source rows or event locators distributed.

```sh
python -I -B order.py /path/to/score.py /path/to/S19A.csv
python -I -B role.py /path/to/score.py /path/to/S19A.csv
python -I -B allocation.py /path/to/score.py /path/to/S19A.csv
python -I -B typical.py /path/to/score.py /path/to/S19A.csv
```

Compare stdout with the matching .txt files. Newton reimplementation
and parent slope fits agree on the original predictions to 1.2e−9.
The reader and labels are shared. Exact rational checks cover the two
permutations, the alternative reference and donor comparisons.

The stages were chosen sequentially, each frozen before its own run.
[plan.md](https://github.com/abarsegov/whales2human/blob/1bec3355a266848f19e4483aee5186acf8547283/experiments/order-repeat/plan.md), [role-plan.md](https://github.com/abarsegov/whales2human/blob/2de4cfa7d485a340eb24c0462ae4d11f13d7dc3e/experiments/order-repeat/role-plan.md), [allocation-plan.md](https://github.com/abarsegov/whales2human/blob/edfa0722a13da418beda70ed1fbd9f1d3c5128de/experiments/order-repeat/allocation-plan.md), [typical-plan.md](https://github.com/abarsegov/whales2human/blob/4eb3415dbb5eb0c41db4bdd32ba5b7eaf5af75d5/experiments/order-repeat/typical-plan.md).
These controls complement [T-5030](https://github.com/DenisSergeevitch/whales2human/pull/5030)
on substituting an earlier pair. Next decisive test requires new dates
with independent source assignments, continuous coverage, both possible
directions of disagreement and enough examples on a common decision
clock. Freeze the fits before observing the next roles.
