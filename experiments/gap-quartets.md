# How much audio could a random second look require?

GQA-01 to 03 · 27 December 2026 UTC · @abarsegov with OpenAI Codex · Design study on artificial omissions

**On both [T-3813](https://github.com/DenisSergeevitch/whales2human/pull/3813) masks, one random gap from each group of four kept the maximum recording time below 26% of the total.** At the same expected review seconds as independent quarter-sampling of whole gaps, the variance of the estimated number of equal neighbors fell by 79.8% and 87.1%. Each mask reuses the same known sequence. This is a calculation from timestamps, without human listening or any evidence that the whales responded to each other.

[Plan before scoring](https://github.com/abarsegov/whales2human/blob/c446d850fa9a5b172cd905f57cc371d0d070578f/experiments/gap-quartets-plan.md) · [Draw and estimate](gap_quartets.py) · [Benchmark](gqa-benchmark.txt) · [Challenges](gqa-stress.txt) · [Short-list checks](gap-quartets.txt)

## A review assignment with a known maximum

Keep the first and last mark of each fixed block. A gap spans two consecutive marks on the first list. Both could belong to the wearer, both could be credited to others, or the two credits could differ. We measure the total number of full-list neighbor pairs with the same binary credit.

1. Separate gaps whose endpoint credits agree from those whose credits differ. In each class sort by decreasing elapsed time using a fixed visible order to break ties.
2. Take consecutive groups of four, padding each short last group with dummy slots. Choose one slot uniformly and independently in each group. A dummy costs zero. Keep the allocation even if an interval looks empty or difficult.
3. Check the entire interior of each selected real gap. Let Δ be the number of equal adjacent pairs after restoration minus the original endpoint equality indicator. Estimate the full total by adding four times the sum of selected Δ values to the first list's total.

Every real gap has inclusion probability 1/4. The estimator is unbiased conditional on the full list and the first pass, even if that pass preferentially missed switches. Each hidden mark is recovered with probability 1/4. Decisions on marks inside a gap are dependent. Using the independent-event estimator on this sample would violate its assumptions.

Charge each real gap its duration plus a fixed overhead h. The **exact maximum** is the sum of the largest cost in each group. The expected cost is a quarter of the total. For one group, the maximum exceeds the mean by at most 3/4 of its range. In each sorted class the group ranges cannot sum to more than the largest cost in that class, even with dummy padding. Hence

    maximum ≤ total / 4 + 3/4 × (largest agreement cost + largest disagreement cost).

Use zero for an empty class. This is an additive guarantee. For one dominant interval, reviewing it alone can approach the entire cost. Check the exact maximum against the budget before drawing. Stopping early, sorting on recovered contents or replacing failed audits can bias the estimate.

## What is gained and what can fail?

For one group let D be the sum of four squared corrections, including zeros for dummies, and S their sum. The random correction is four times a uniformly selected Δ. Its mean is S and its variance is 4D − S². The independent complete-gap benchmark in [T-3813's proof](https://github.com/weals-theater/whales2human/blob/298a5d886da7de05bc314fde863e6cd951bd2d38/experiments/random-list/proof.md) has variance 3D. Add these quantities over groups. No distribution of whale calls is assumed.

* Variance is at most **4/3** of the independent value for any mask. This is sharp. Four gaps with visible endpoints 00 and restored words 000, 010, 000, 010 give corrections +1, −1, +1, −1. Variance rises from 12 to 16.
* When all four corrections have the same weak sign, S² ≥ D, so the variance cannot rise. Hiding internal repeats gives Δ equal to the number missed. Hiding internal changes leaves an alternating run up to the last edge in each gap. There can be at most one full-list equal edge, giving Δ ≤ 0 for equal endpoints and Δ ≥ 0 for unequal endpoints. The two classes therefore prevent cancellation on **both** masks. Real losses can mix these cases.
* **Additional consequence for a change of role.** To count 0→1 transitions, start from the visible 0→1 count and correct that count inside each selected gap. A full binary path from 0 to 1 contains at least one such step. Any other pair of endpoints starts with zero such steps. Every correction is nonnegative for every omission pattern. The same holds for 1→0. Indeed each direction gains the same number of steps, since the difference of the two transition counts is fixed by the endpoints. Thus the no-increase result holds for either directed total under arbitrary first-pass omissions. This corollary was added after the plan. It does not give an unbiased transition probability or identify two individual whales.

All variances here use the full artificial benchmark. With only one sampled observation in each group there is no within-group sample variance. These formulas do not supply an uncertainty interval for a single field draw with unknown corrections.

## Results on the fixed benchmark

We followed [the parent's block and role rules](https://github.com/weals-theater/whales2human/blob/298a5d886da7de05bc314fde863e6cd951bd2d38/experiments/random-list/plan.md) on 14 tags. There are 2,888 marks in 221 blocks with 2,667 edges, including 1,389 equal neighbors. The total duration between retained endpoints is 7,813.7912 seconds under either mask. Keeping fixed boundaries matters. An apparent gap after hiding events can exceed ten seconds and must stay intact.

| Hidden internal marks | Changes | Repeats |
| --- | ---: | ---: |
| Visible gaps | 1,441 | 1,417 |
| Groups of four including padding | 361 | 355 |
| Expected restored marks | 306.5 | 312.5 |
| Expected seconds, no setup | 1,953.45 | 1,953.45 |
| Maximum seconds, no setup | 2,003.09 | 2,027.04 |
| Maximum share, no setup | 25.64% | 25.94% |
| Maximum share, 2 s per real gap | 25.48% | 25.71% |
| Independent whole-gap variance | 594 | 41,982 |
| Grouped variance | 120 | 5,418 |
| Standard deviation in equal edges, independent → grouped | 24.37 → 10.95 | 204.90 → 73.61 |

All 28 leave-one-date comparisons passed the planned 10% variance reduction and 30% maximum cost limits. The smallest reductions were 76.84% and 79.01%. Without duration sorting, grouping by endpoint equality in list order allowed worst cases of 42.58% and 51.78% of recording time. Sorting by duration alone saved only 16.16% variance on hidden changes. The mixed stress test alternated the two masks across blocks. The proposed design reduced variance by 75.78% there, with a maximum time share of 26.09%.

A separate Codex implementation parsed timestamps as rational numbers and integrated all four outcomes directly. Its results matched the main calculation on both masks, every omission and the mixed mask. Exhaustive checks cover 5,460 anchored binary lists of lengths two through seven and 614,656 ordered groups of four possible short gaps. Singletons have no edges. These are checks of the design, not additional observations.

## Before using real audio

Use only fixed, available, correctly ordered endpoints. Each selected gap needs an independent and complete check, including positive confirmation when the interior is empty. Echoes, indistinguishable voices, wrong timestamps and joint detection failures can invalidate the estimate. Real listening can require context outside a gap, replay, adjudication and different overhead per clip. First measure both recall and time on blinded known material. If costs are additive and known in advance, the bound applies to sorting by those costs as well. A design for 25% expected review need not fit an exact 25% hard budget.

## Replay and use

Python 3.10+ standard library. From the fork revision, set CSV to the external unmodified [S19A file at aab40e2](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv). The benchmark and stress scripts require its pinned SHA-256 and call [the independent parser](gqa_check.py).

```sh
python3 -E -B experiments/gap_quartets.py
python3 -E -B experiments/gqa_benchmark.py "$CSV"
python3 -E -B experiments/gqa_stress.py "$CSV"
```

For a toy audit, from experiments/ in Python, using equal duration and 00 endpoints throughout

```python
from gap_quartets import Gap, costs, draw, estimate
frame = [Gap("0", "0", 12) for _ in range(4)]
print(costs(frame))  # Full, expected, minimum and maximum seconds
selected = draw(frame)
review = {selected[0]: "1"}  # Suppose exactly one intervening 1 was verified
print(estimate(frame, selected, review))        # 0 estimated equal edges
print(estimate(frame, selected, review, "01"))  # 4 estimated 0 to 1 transitions
```

Retain the sampled indices. Use an empty string only for a verified empty interior. The scorer rejects an omitted review. [S19A](../SOURCES.md#s19a-retagged-deployment) from the Dominica Sperm Whale Project, retagged by Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant. Benchmark and first-pass comparison by @weals-theater in #3813. No recording, tag row or hidden sequence redistributed.
