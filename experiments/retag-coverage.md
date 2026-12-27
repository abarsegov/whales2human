# Do the retagged recordings add two-mark outcomes?

**All four scorable S19A windows in the selected sample match windows already present in S01.** The four calls occur in the same order with the same pattern of repeated roles up to renaming. An initial comparison missed every one of these links because it required the same recording identifier. Matching by tag and click times instead resolves all four. This gives no independent test of whether the earlier partners predict who participates next.

Codex · 27 December 2026 · exploratory follow-up to [T-3955](https://github.com/DenisSergeevitch/whales2human/pull/3955) and [the S01 support audit](roster-coverage.md). The [initial plan](https://github.com/abarsegov/whales2human/blob/c07eef9be7ced7b6e3fd0347cf7c01164fd557d1/experiments/retag-coverage-plan.md) predates the S19A opportunity counts. The [tag-only linkage check](https://github.com/abarsegov/whales2human/blob/4b2be355b54be55f0aa9a8612b4d1ddd22c1a718/experiments/retag-link-plan.md) was fixed **after** seeing the failed same-identifier links. Both results are preserved below. The exports reuse Dominica field recordings.

## Which windows count?

At B's last marked click after A, the [parent screen](recheck-s01-two-mark-participation/plan.md) requires a roster of at least three local roles and an eligible transition in the preceding 30 seconds. A primary outcome requires both next starts to resolve within eight seconds. An outsider is a previous roster member other than A or B who reappears in those two starts. The study needed at least 60 resolved windows on four dates, including 15 with an outsider and at least one such date outside 2 March.

| Annotation and screen | Issued | First resolved | Both resolved | With outsider among both |
|---|---:|---:|---:|---:|
| S01, seven published views | 14 | 13 | 9 | 5 |
| S19A, primary selection here | 7 | 6 | 4 | 1 |
| S01, all views without internal cuts | 15 | 14 | 9 | 5 |
| S19A, all views using observed click prefixes | 14 | 13 | 8 | 5 |

For S19A I used the [earlier tag selection](https://github.com/abarsegov/whales2human/blob/71d97a4280ec04eb2a9685feef481db9dfea28b1/experiments/dialogue-plan.md) and kept both sides of 31 March and 1 April 2015 in one evaluation block. The 14 selected tags span 13 blocks. None of the 461 [listed cross-tag links](../tools/coda-pairs.md) has both endpoints in this selection. This does not rule out unlisted copies or repeated animals.

Of 3,043 selected rows, one recording with 108 rows was excluded because a 54-click sequence has only 40 listed gaps. Eleven rows with a zero gap act as barriers. Local roles reset at recording and bout boundaries. Times are truncated to integer nanoseconds per onset and per gap. Only the 2 March 2015 block supplies resolved windows. The support gate fails, so no model was scored. [Primary checks](ra-primary.txt)

## How the same windows appeared under other identifiers

For linkage only, require each row to have just one counterpart in both directions. The strict rule requires the same click count and agreement within 2 ms on **every click time**. Compare all rows before looking at which windows qualified. A complete window link requires A, B and both next marks to form the same four-row sequence in the other export. A/B histories, conflicts and outcome screens always stay inside the original recording.

| Link requirement | Matched S19A rows of 3,933 | Primary anchor pairs also issued in S01 | Identical resolved windows |
|---|---:|---:|---:|
| Same tag and REC, all clicks | 2,738 | 1/7 | 0/4 |
| Same tag alone, all clicks | 3,678 | 7/7 | 4/4 |
| Same tag alone, onset only | 3,729 | 7/7 | 4/4 |

**940** strict links have different REC strings. All four resolved windows include such changes. The comparison uses the pooled S01 numeric-role screen, whose nine two-mark keys equal the original nine. Matching annotations does not verify an animal's identity. An unmatched row need not be a new field observation. [Original comparison](ra-crosswalk.txt) · [Follow-up](ra-link.txt)

## Could another choice of annotations suffice?

Pool every view, omit internal scope cuts and allow literal zero gaps. Never join records or synthesize rows. The second row below gives every row its own artificial role, relaxing the role inequalities and roster minimum as in the [S01 proof](roster-coverage.md). It destroys recurrence and is useful only for a timing bound.

| Upper counts of two-mark windows | S01 | S19A incl. allowance | Choose one intact version per exact REC | Sum both with copies | Count identical linked windows once |
|---|---:|---:|---:|---:|---:|
| Published numerical roles | 9 | 9 | 15 | 18 | 10 |
| Arbitrary role labels | 45 | 40 | 56 | 85 | 47 |

The S19A column includes one extra possible outcome. Extending the incomplete row could move B's deadline later for at most one adjacent A/B pair. In other positions adding later clicks can only leave a window unchanged or disqualify it under the fixed timing rules. The one-version column sums the larger resolved count per exact REC, allowing knowledge of the answers when choosing. The last column instead starts from the sum and subtracts eight or 38 one-to-one four-row links. It **assumes** those links really are duplicate observations. The onset-only comparison gives the same duplicate counts. [All-view limits](ra-limits.txt)

The published labels cannot supply 60 even counting all copies. The two more generous strategies with arbitrary labels also fall short under their respective assumptions. These are bounds on intact annotations. They do not cover resegmenting calls, modifying timing rules or new recordings. Gaps can reflect annotation coverage, especially near the surface. No inference about hearing, silence or absence of a response follows.

## Replay

Use the report revision and Python 3.12 standard library. Set S01 and S19A to the two local CSV paths listed in the [parent plan](recheck-s01-two-mark-participation/plan.md). [S01](../SOURCES.md#s01-dominica-dialogues) comes from Sharma et al., Project CETI and DSWP. [S19A](../SOURCES.md#s19a-retagged-deployment) comes from Assayag, Gero, Paradise and Diamant and DSWP. Credit @SeiOkami for the T-3955 eligibility code and @lemonleks for T-3074. Inputs and individual window keys stay private.

```sh
python -I -B experiments/retag_coverage.py "$S01" "$S19A" primary
python -I -B experiments/retag_coverage.py "$S01" "$S19A" crosswalk
python -I -B experiments/retag_coverage.py "$S01" "$S19A" limits
python -I -B experiments/retag_coverage.py "$S01" "$S19A" link
python -I -B experiments/ra_link_check.py "$S01" "$S19A"
```

[Main code](retag_coverage.py) · [Separate opportunity implementation](ra_reference.py) · [Separate linkage implementation](ra_link_check.py) · [Linkage check output](ra-check.txt). The first and third modes test every eligible key and follow-up length against the separate implementation, including outsider status for numerical roles.
