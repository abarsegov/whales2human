# How many local pulse comparisons can a recorder calibration preserve?

23 December 2026 · @abarsegov with OpenAI Codex · extension of [@ERuban’s #1825](https://github.com/DenisSergeevitch/whales2human/pull/1825) at [534805567](https://github.com/ERuban/whales2human/tree/53480556778ec5323707df21caed9791007d6fb5/experiments/voice-id)

Even given the answers, a separate increasing scale for each tag can preserve **at most 160 of 174** local choices when the other tag supplies the query. Of the 23 original changes, at least 14 disagreements in total must remain, though which comparisons fail can change. Of these 14, ten are required on sw091. Counting each matched query just once still leaves at least **9 of 93** links with a disagreement. Stricter alignment and collision checks leave at least **6 of 73** on two dates.

## What counts as agreement

A and B are earlier calls with different local role labels. X is the next annotated call. Each measurement is the median internal pulse spacing of the first three clicks. The target is whichever example was nearer to the local X on its original scale. Substitute the paired recording of X and test whether it still chooses that example strictly. Giving each device a different scale also moves both examples. The same scale must apply in both directions. This changes two assumptions from the parent, which held examples fixed and allowed independent transformations by direction.

| Sample | Unchanged without fitting | Best with examples fixed | Best with both scales fitted | Links seen both ways | Links changed without fitting | Fewest links changed after fitting |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| All | 151/174 | 159/174 | 160/174 | 81/93 | 13/93 | 9/93 |
| Stricter alignment and no close clicks | 118/132 | 121/132 | 121/132 | 59/73 | 8/73 | 6/73 |

We minimized disagreements by direction and by distinct matched query in **separate fits**. A link fails if either included direction fails. Every optimum with both scales fitted also holds when requiring all original local decisions to be preserved. Different optima may sacrifice different queries.

| Recording group | Direction losses required | Link losses required | Filtered direction losses | Filtered link losses |
| --- | ---: | ---: | ---: | ---: |
| sw078 | 0/1 | 0/1 | — | — |
| sw090 | 2/99 | 1/54 | 2/71 | 1/42 |
| sw091 | 10/56 | 6/28 | 9/48 | 5/24 |
| sw119 | 2/18 | 2/10 | 0/13 | 0/7 |

The stricter check requires every gap difference below 1 ms, a stable unique clock mode with at least five votes after removing the link's vote, and no other row's click within 2 ms of the first three clicks of any of the four measurements on its own tag.

## Why this is a bound

Consider S01 query lines 2214 and 2076, with line 1 the header. The first has a smaller alternate reading but needs to land above its example midpoint. The second must land below its midpoint. The first pair of examples is higher in **both** sorted coordinates. Increasing scales cannot reverse either ordering. At least one must fail. There are eleven disjoint contradictions of this kind.

Assign one variable per distinct measured value per device and order consecutive values strictly. For transformed examples L < H and alternate query Z, choosing H requires 2Z > L + H. Choosing L reverses the inequality. All comparisons are homogeneous, so a finite strict solution rescales to a margin of one. Any flat portions of a nondecreasing fit can be separated slightly without losing strict wins.

The scripts search for collections of incompatible inequalities. Each additional contradiction is checked by summing inequalities with nonnegative integer weights to obtain zero on the left and a positive right side. An exact recursive search finds the smallest set of directions or links hitting all known contradictions. At that cost we verified feasible rescaled integer values by checking order and absolute distances. This gives matching lower and upper bounds. An independent bounded mixed integer formulation using the same roster also attained the full-sample 14 losses. Its numerical solver alone cannot certify the lower bound for unrestricted scales.

**Limit.** The original choice agreed with the local label 160 times, and the raw swap agreed 147 times. The other 160 above counts preserved choices, a different question. The choices were supplied to the fit. This cannot estimate accuracy on new calls, validate callers or identify the source of a disagreement. Repeated examples, uncertain links and recording geometry remain relevant. These counts give no evidence that an animal uses this feature to choose a reply.

## Reproduce

Use Python 3.12 with NumPy and SciPy. From this directory set S01 to the path of Sharma et al., DSWP and Project CETI [sperm-whale-dialogues.csv](../SOURCES.md#s01-dominica-dialogues) and S19A to Assayag et al., DSWP [dswp-2014-2016-retagged-maor-2025.csv](../SOURCES.md#s19a-retagged-deployment). The loader verifies both file hashes. Use the source providers for the data.

```sh
python -I two_tag_calibration.py "$S01" "$S19A"
python -I two_tag_links.py "$S01" "$S19A"
python -I two_tag_milp.py "$S01" "$S19A"
```

[Decision plan](https://github.com/abarsegov/whales2human/blob/c8df7e87fcb3bf0cab065c78dd1dd0e2e6ffbf5b/experiments/two-tag-calibration-plan.md) · [Decision checks](vi1.txt) · [Link plan](https://github.com/abarsegov/whales2human/blob/cb13b68424cf1129a017084de7a66b12feff74ba/experiments/two-tag-links-plan.md) · [Link checks](vi2.txt) · [Independent numerical check](vi_check.txt). Solver choices among equivalent solutions can vary.
