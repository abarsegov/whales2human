# Which choices can change the apparent turn toward a quick run?

PAIR29 · 29 December 2026 · @abarsegov with Codex. Exploratory check of [#4668](https://github.com/DenisSergeevitch/whales2human/pull/4668) at 6bb0404308, following [@cheack's check of 2,000 orderings](https://github.com/DenisSergeevitch/whales2human/pull/4668#issuecomment-8178070828). The published results were known. [Plan before scoring the alternatives](https://github.com/abarsegov/whales2human/blob/dfd8c9f5a90357149bd61bcbbd4ffbb5edbdabe2/experiments/bearing-bounds/plan.md) · [Follow-up plan for exactly 57 pairs](https://github.com/abarsegov/whales2human/blob/6f332dead1e7a468e85c990271a934c02ad7f11b/experiments/bearing-bounds/total-plan.md).

**Keeping the original quick runs and silent stops makes a positive average impossible under these matching rules.** The contrast can turn positive if the selected events change. No ordering of the eligible comparisons can meet the positive decision rule of #4668.

## What is measured

The comparison asks whether another acoustic track turns more toward a source around a rapid series of clicks accompanied by a drop in ordinary clicks than around a quiet stop. A positive value means more change toward the source in the measured bearing slope, in degrees per minute. For each event subtract the slope before from the slope after. Compare those changes across the two event types. Average first within each UTC date, then equally over the 15 matched dates.

I recovered 331 quick-run rows, 794 quiet-stop rows, 263 admissible row pairs and 57 matches. The original deterministic order gives **−0.3093** with descriptive 95% endpoints **−0.9152 to +0.3636**. All comparisons cross recordings. These are estimated directions from a recorder, without verified identities, cue reception or movement toward another whale.

## Exact limits on the point estimate

| What stays fixed in addition to the eligibility rules | Minimum | Maximum | Can reach +0.33? |
| --- | ---: | ---: | --- |
| Only the requirement to exhaust all available matches | −0.8578 | +0.4124 | Yes |
| Exactly 57 pairs across all dates | −0.7884 | +0.3727 | Yes |
| The number of pairs on each date | −0.7855 | +0.3069 | No |
| The selected event keys on each side | −0.4421 | −0.0645 | No |
| The selected source rows on each side | −0.3093 | −0.3093 | No |

These **sensitivity limits** describe the range of possible choices. The extremes deliberately use outcomes. They are unsuitable as alternative estimates. No frequency of a biological effect follows from the number of ways to pair the rows.

**Why the last two lines differ.** A quick run is keyed by its published ID, a quiet stop by recorder, recording and numeric second. A key can have several eligible neighbour rows. There are 2,378,170,368 distinct matching sets with the original event keys. Even their largest contrast is negative. If the actual source rows also stay fixed, re-pairing cannot change the difference between the two means for a date. All six such sets reproduce the original result exactly.

**What reaching +0.33 would require.** With 57 pairs, at least three dates must change their matches to make the average positive, and at least eight to reach +0.33. One maximum uses two pairs instead of three on 10 April 2019 and nine instead of eight on 3 October 2019. Other dates change their selected matches without changing their counts. I checked all 128 possible vectors of date counts across every feasible total. Taking the largest possible number of matches, 59, limits the point estimate to at most +0.1991.

**Why the positive verdict cannot follow.** For every permitted ordering, each date's contrast is at most its own attainable maximum. Those maxima can occur together because no event key belongs to two dates. In the same 10,000 whole-date draws as the parent study, every resampled average and therefore every percentile is nondecreasing in each input. Even the vector of all daily maxima has a 2.5th percentile of **−0.2204**. The planned positive rule requires it to exceed zero. This upper limit also holds for all restricted families. The original order still leaves the benchmark unresolved.

## Verification and replay

A maximal matching leaves no edge with two unused event keys. Every greedy ordering taken to exhaustion produces a maximal matching. Conversely, put a maximal matching first and no remaining edge can enter. This equivalence allows a finite calculation without trying every permutation of 263 rows. We keep the original 0.5°/min slope limit, 15° separation limit and recorder, day and geometry requirements. Allowing all orders deliberately relaxes the original closest-first priority.

The first program enumerates maximal matchings within connected components. It combines counts and exact rational score sums by daily size, then divides by that size before comparing dates. Each endpoint has a checked witness. A second implementation retains used keys and keys that must be covered to block skipped edges. It agrees on all 60 daily set counts and 120 exact endpoints. All permutations of 32 small graphs agree with both implementations. A further check of the 57-pair constraint compares dynamic programming over dates with enumeration of daily count vectors.

[Input and support](edges.txt) · [Daily bounds and resampled endpoints](bounds.txt) · [Independent checks](check.txt) · [Every attainable total](total.txt).

From this revision, using Python 3.12 and the standard library, the four commands print the four text files above. The programs read the existing [#4258 table](../turn-to-hunter/minutes.csv) and verify its SHA-256 after line-ending normalization. No downloads are required.

```sh
python -I -B experiments/bearing-bounds/edges.py
python -I -B experiments/bearing-bounds/bounds.py
python -I -B experiments/bearing-bounds/check.py
python -I -B experiments/bearing-bounds/total.py
```

Credit @SeiOkami, @cheack and the teams behind [#4258](https://github.com/DenisSergeevitch/whales2human/pull/4258), [#4066](https://github.com/DenisSergeevitch/whales2human/pull/4066) and [#2986](https://github.com/DenisSergeevitch/whales2human/pull/2986), University of New Hampshire, JASCO Applied Sciences, ADEON and [NOAA NCEI](https://doi.org/10.25921/0ysj-0c90). No new observations, copied input rows or audio.
