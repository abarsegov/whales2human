# One clock forces a long-span discrepancy, but the next-start subset still fits

**On 29 April 2014, one constant relative rate cannot keep all 126
long- and short-span contrasts within 10 ms.** The smallest possible
maximum is between 14.043 and 14.044 ms. The discrepancy disappears
under either of two screens. Requiring final-interval agreement brings
the minimum maximum below 8.438 ms. Requiring both following B starts
leaves three comparisons there and 133 on 1 April 2015. All 136 are
compatible with zero change in corrected lag within each direction
and uninterrupted segment. This is a feasible assignment, with no
estimate of how the whales timed their calls.

@abarsegov with Codex · 27 December 2026 · exploratory follow-up to
[@SeiOkami's T02](https://github.com/DenisSergeevitch/whales2human/pull/3986).
[Plan before the joint fit](https://github.com/abarsegov/whales2human/blob/caf95e631992b5b9e3b8768cc462e4b843c80b26/experiments/shared-terminal-rate-plan.md).
The [separate pair results](terminal-edges.md) were known. Those tests
let the least favorable clock depend on the pair. This test requires
one rate and one adjustment per mark across the whole segment.

## How much variation is unavoidable?

Each value in the last two columns is the smallest attainable maximum
absolute change in corrected terminal lag, rounded **up** to 0.001 ms.
Each segment has its own common scale, shared across both directions.
Comparisons are only within a direction. Short spans are at most 30 s
on B. Full spans include short ones. The relaxed set drops cadence,
role matching across cues, block matching and next-start requirements.

| Paired segment | Short pairs | All pairs | Short, ms | All, ms |
| --- | ---: | ---: | ---: | ---: |
| 29 Apr 2014 | 76 | 126 | 4.017 | 14.044 |
| 19 Mar 2015 | 3 | 3 | 0 | 0 |
| 31 Mar 2015 | 121 | 1,521 | 6.658 | 8.026 |
| 1 Apr 2015 after clock break | 114 | 484 | 0 | 0 |

[Full results](ts-joint.txt). One direction alone fails on 29 April.
Two of the 22 single-cue deletions restore compatibility at 10 ms.
At ±5 ms per timestamp and ±100 ppm, every segment admits zero.
Even under the primary ±1 ms and ±50 ppm assumptions, the identity
of the discordant pair may depend on the rate. No single pair was
identified as necessarily exceeding 10 ms.

[Restricted sets](ts-masks.txt). Requiring last intervals to agree
across views within 2 ms leaves 120 of the 126 comparisons on 29 April,
with an upper bracket of 8.437 ms. Restricting instead to both next
starts across all segments gives 136 comparisons involving 27 cues.
All 136 also pass the interval check. Zero pass both prior pulse screens.
There are no such next-start comparisons on 19 or 31 March. These
relaxed alternatives reuse signals and dates. They do not provide
136 independent trials or change the original eight scored pairs.

## Exact decision and independent check

Work in milliseconds on the second tag in T02's fixed tag ordering.
For cue i, let x and y denote terminal timestamps on the first and
second tag regardless of source credit. At relative scale s the lag
centre is cᵢ = yᵢ − s xᵢ, with radius w = e(1 + s) for raw mark error
e. A constant offset cancels. We require an adjusted zᵢ in each
interval and |zᵢ − zⱼ| ≤ T on each compared pair. A vertex is a
linked cue. A graph edge is a comparison from the fixed roster.

For a fixed s this is feasible exactly when every connected pair
satisfies |cᵢ − cⱼ| ≤ 2w + dᵢⱼ T, where d is the smallest number of
edges along a path between them. Necessity follows by summing edge
bounds. For sufficiency set zᵢ to the minimum of cⱼ + w + dᵢⱼ T
over vertices j in the same component, including i. The inequalities
keep this inside the interval and neighbouring values differ by at
most T. Each inequality gives a linear constraint on s. Intersect all
of them with the allowed rate range, including across components.

The [main calculation](shared_terminal_rate.py) uses rational arithmetic
and bisects T on the microsecond grid. A [second solver](ts_check.py)
propagates upper bounds at a trial rate and uses violations to narrow
the rate range. Both agree on 10 ms decisions, bracket endpoints and
single deletions. [Constructed checks](ts-fixtures.txt) include an
example where either edge works alone and using one middle mark forces
at least 11 ms.

A rate fitted to the entire record is unsuitable for forecasting.
A remaining discrepancy could involve a changing path, non-affine
clock error, incorrect links or inaccurate terminal clicks. The
conditional fit cannot distinguish them. The last two dates belong
to one encounter group. Missing outcomes do not establish silence.

## Replay

From the repository root with Python 3.10+, Git and the unchanged
S19A CSV, run the following offline commands.

```sh
python -I -B experiments/shared_terminal_rate.py retag.csv fixtures
python -I -B experiments/shared_terminal_rate.py retag.csv joint
python -I -B experiments/shared_terminal_rate.py retag.csv masks
```

The [T02 plan](recheck-paired-terminal-clock/plan.md) and
[TE code](terminal_edges.py) pin the versions and establish the links.
[S19A](../SOURCES.md#s19a-retagged-deployment) from Assayag, Gero,
Paradise and Diamant, Dominica Sperm Whale Project. [S06 v2](../SOURCES.md#s06-depth-and-posture)
attachment limits from Jacobs et al. (CC BY 4.0) via #1632. Code and
aggregates only.
