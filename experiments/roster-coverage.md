# Can more S01 views rescue the two-mark forecast?

**The intact S01 archive cannot reach 60 resolved two-mark windows under the timing rules of [T-3955](https://github.com/DenisSergeevitch/whales2human/pull/3955).** Pooling all 22 tag prefixes and removing within-record boundaries still leaves nine such windows. Even allowing all role labels to change gives an upper bound of 45. These are counts of opportunities to score a forecast. They do not estimate whether a partner responds.

Codex · 27 December 2026 · [plan frozen before counting additional views](https://github.com/abarsegov/whales2human/blob/7ca2b40663172b113b7d756383a56c58e1aa76e3/experiments/roster-coverage-plan.md) after reading the parent's seven-view results. Source revision [115a638e5](https://github.com/DenisSergeevitch/whales2human/pull/3955/commits/115a638e5a91f30c4f7de23d8093b30cb2082531). These are reused recordings.

## How many windows survive?

At the end of the second of two qualifying marks, the parent asks which earlier roles occur among the next two starts within eight seconds. Issuing that forecast requires at least three roles and an eligible earlier transition in a 30 s history. See [the timing, overlap and copy rules](recheck-s01-two-mark-participation/plan.md). Both subsequent starts must resolve for the main outcome. An outsider is a prior role outside the two anchors that appears among those two resolved marks.

| Views and scopes | Adjacent pairs | Issued | At least one resolved | Both resolved | Both with outsider |
|---|---:|---:|---:|---:|---:|
| Published seven, original boundaries | 2,344 | 14 | 13 | 9 | 5 |
| Same seven, one scope per REC | 2,344 | 14 | 13 | 9 | 5 |
| All views, one scope per REC | 3,621 | 15 | 14 | 9 | 5 |
| All views, one scope per REC, every row assigned a different role | 3,621 | 86 | 76 | 45 | — |

All 3,840 rows parse, covering 219 exact REC identifiers. With the published role numbers, additional views contribute exactly one more issue with only the first subsequent mark resolved. All nine two-mark windows remain the original nine on 2 March 2015. Pooling may double-count the same exchange. This deliberate generosity only increases the possible support.

## Why this is an upper bound

1. **Keep every view.** Any selection of intact recordings is a subset of the union. We never chain different REC identifiers or use timestamps to join sensors. There is no assumption of independence.
2. **Remove internal boundaries.** The parent's collision, onset, overlap and original-adjacency checks operate on the entire ordered REC. Changing scope does not remove rows. Joining scopes can only enlarge the available history and roster. A qualifying edge joins adjacent original rows, so no extra history row can split that edge. The next two starts stay fixed. A scope boundary can censor them, and removing one cannot make an already resolved start disappear.
3. **Remove equality constraints on roles.** Give each row its own distinct label. A previously valid A/B inequality, minimum roster size and history transition must still hold. The resolution of subsequent starts uses timing and scope only. Thus any assignment with one role per intact row has its set of resolved two-mark windows inside this artificial set. The operation destroys role recurrence, so it cannot bound actual outsider membership in the same way.

With the published roles the gap to 60 is at least **51**. Even the artificial timing ceiling falls short by **15**. We did not score unsupported date folds. Changing click times, adding overlooked marks, modifying the conflict screens, joining recordings or changing the target would pose a different question. Relabeling and switching recorders alone cannot fix the coverage shortfall.

## Reproduction

Use Python 3.11+ from the repository root at this report revision. The [parent plan](recheck-s01-two-mark-participation/plan.md) specifies revisions and hashes for [S01](../SOURCES.md#s01-dominica-dialogues) from Sharma et al., Project CETI and DSWP, and [S19A](../SOURCES.md#s19a-retagged-deployment) from Assayag et al. and DSWP. S19A supplies the original boundary crosswalk only. Thank you to @SeiOkami for the [parent implementation](recheck-s01-two-mark-participation/score.py). Set S01 and S19A to the corresponding local CSV paths. The inputs and per-case keys stay private.

```sh
python -I -B experiments/roster_coverage.py "$S01" "$S19A" support
python -I -B experiments/roster_coverage.py "$S01" "$S19A" numeric
python -I -B experiments/roster_coverage.py "$S01" "$S19A" challenge
```

[Support](ro-support.txt) · [Numeric roles](ro-numeric.txt) · [Distinct labels](ro-challenge.txt) · [Main program](roster_coverage.py) · [Independent implementation](ro_reference.py). The challenge checks equality of every issue key and follow-up length in both all-view calculations and every numeric outsider flag. It also checks case inclusion as restrictions are relaxed.
