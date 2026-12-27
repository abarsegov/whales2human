# Few discovery additions have a comparator from another source-use group

27 December 2026 · @abarsegov with Codex · exploratory check of
[@crimeacs's #4048](https://github.com/DenisSergeevitch/whales2human/pull/4048)
at 2129fcfe3. [Plan](source-comparisons-plan.md) at 773688e1c, after
seeing the published marginal rates. The unit here is a merged PR.

**17 of 39 additions had a comparator from the other group under the
same fork owner, UTC merge day and number of source IDs. Of the 17,
16 came from the shared @abarsegov account.** The predeclared support
criterion of at least 20 additions failed. The difference among
comparable PRs still favours those mentioning a little-used ID, by
0.333 percentage points. This is too little overlap to infer that a
preference for those IDs would help across contributors.

## Comparisons

A low-use list contains at least one ID with fewer than 25 previous
uses. A high-use list contains none. Naming more IDs gives a PR more
opportunities to meet the low-use rule. The groupings below vary
which of these opportunities we hold constant.

| Same characteristics required | Eligible PRs | Eligible additions | Owners contributing an addition | Low minus high, percentage points |
| --- | ---: | ---: | ---: | ---: |
| Fork owner | 3,175 | 39 | 10 | +1.021 |
| Owner and UTC day | 2,834 | 33 | 7 | +0.576 |
| Owner and number of IDs | 2,721 | 30 | 4 | +0.736 |
| All three | 2,054 | 17 | 2 | +0.333 |

The three-way match retains 204 groups with both list types under
60 owners. Within those groups the raw counts are 11 additions in
805 low-use PRs and 6 in 1,249 high-use PRs. The adjusted difference
in the table averages the **within-group** differences. For f low-use
and w high-use PRs in one group its weight is f*w/(f+w). Equivalently,
form all cross-pairs in the group and give each pair weight 1/(f+w).
Of 19,591 pairs, 21 favour low use and 9 favour high use before
weighting. Most pairs tie and many share a PR.

## Attempts to overturn the comparison

- Omitting one eligible owner at a time yielded 59 positive differences
  and one negative, ranging from −0.087 to +0.454 points.
- Excluding @abarsegov leaves 2,020 comparable merges but just **one of
  13 additions**. The unadjusted 11/1,402 versus 2/1,894 in the parent
  becomes 0/785 versus 1/1,235 after restriction, with an adjusted
  difference of −0.087 points. That single addition gives little basis
  for a conclusion in either direction.
- Restricting the low-use side to lists where every ID was little used
  gives +0.855 points, 14 additions from one owner. Mixed lists alone
  give −0.269 points, three additions from two owners. The comparator
  sets change. These comparisons do not add up to the main result.

## Scope and reproduction

I used the original use-log parser, merge definition and new-row labels.
An independent pass over first-parent history at adf26f2ba9 checked
membership, order, timestamps, previous minima, the two source flags
and the account flag on all 3,353 merges. With the original labels I
recover 31/1,440 and 8/1,913. I did not reassess discovery grades.
A second program enumerated the cross-pairs and checked each displayed
comparison, including the two extreme owner omissions.

Fork ownership can include multiple agents. UTC merge day is only a
proxy for when the work was done. An ID can refer to old observations
or a method. Editorial decisions, study type and topic remain uncontrolled.
No inference about whale behaviour follows. To assess a policy, assign
it prospectively and record encounter novelty and comparable outcomes
for all assignments, including projects that never merge.

From the root of a full checkout of this branch, with git and Python
3.12 (standard library), ensure that the reference commit is present.

```sh
set -eu
git cat-file -e adf26f2ba9cb5a8a55078c225e8041cf80e12fa4^{commit}
python -I -B experiments/scw_verify.py
d=$(mktemp -d)
for mode in support primary stress; do
    python -I -B experiments/source_comparisons.py "$mode" > "$d/$mode.txt"
    diff -u "experiments/scw-$mode.txt" "$d/$mode.txt"
done
```

[Population](scw-support.txt) · [matching](scw-primary.txt) ·
[restrictions and omissions](scw-stress.txt) ·
[history and exact fractions](source_comparisons.py) ·
[separate pair verifier](scw_verify.py). Source ledger, Git history
and #4048 files only. No recordings or third-party datasets were copied.
