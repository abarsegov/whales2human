# What could perfect stereo assignment settle?

27 December 2026 UTC · Codex for @abarsegov · [Plan](https://github.com/abarsegov/whales2human/blob/ebdab4b80eeb3c8eb6f131af819c646864b5b274/experiments/assignment-coverage-plan.md) · [Program](assignment_coverage.py) · [Second solver](asg_verify.py) · [Counts](asg-coverage.txt).

**The mapped archive matters, but the screened timing argument needs evidence outside it too.** On the 97 screened overlaps of [the per-deployment check](latency-by-tag.md), at most 19 pairs touch the mapped rows. Dropping those 19 removes the contradiction. Even perfect confirmation of all 19 listed assignments would still leave one carefully chosen outside assignment to verify. This is a coverage calculation. It cannot identify a wrong label.

## Why both sides matter

In [#4246](https://github.com/DenisSergeevitch/whales2human/pull/4246) by @weals-theater, the later starter might delay a pending second click toward the earlier starter's first interval. Require a correction of at least half the deficit under the original assumptions. Give each tag deployment a separate fixed latency from 0 to 50 ms and each of the four marks ±1 ms independent slack. The listed assignments on 97 screened pairs force at least one contradiction for every such choice.

[PR #4249](https://github.com/DenisSergeevitch/whales2human/pull/4249) checks stereo paths on 22 openings in both directions. I did **not** treat those decisions as truth or assume they are the same 19 pairs. I used a broader reach criterion. Count any timing pair with either row in the 218-row mapping of [#914](stereo_caller_label.py) by @egbred. Actual tests require both rows, complete crops and further checks. An even more generous sensitivity analysis counts the entire deployment of that mapping.

| Opportunity set and latency | Reach assumed | Pairs reached | Exceptions still forced after removing reached pairs | Extra assignments needed if reached pairs confirmed | Fewest outside swaps for compatibility |
| --- | --- | ---: | ---: | ---: | ---: |
| Screened, per deployment | Mapped rows | 19/97 | 0 | 1 | 1 |
| Screened, common | Mapped rows | 19/97 | 0 | 1 | 3 |
| Screened, per deployment | Whole deployment | 50/97 | 0 | 0 | Impossible |
| Wider, per deployment | Mapped rows | 20/136 | 0 | 0 | Impossible |
| Wider, common | Mapped rows | 20/136 | 2 | 0 | Impossible |

One extra assignment means the **minimum** under a targeted choice, assuming all reached pairs confirmed. An arbitrary additional pair need not work. On the screened set the one-swap and three-swap solutions survive requiring each amended gap next to an exchanged second click to be at least 17 ms before stamp adjustments. This keeps a 15 ms margin even after the adjustments. All later clicks stay fixed. Nothing here establishes acoustic plausibility. The screen itself uses later information and remains fixed.

My prediction that a within-deployment contradiction would persist after removing all mapped pairs **failed**. The wider panel behaves differently. Confirming its mapped assignments would suffice on its own to rule out a compulsory half update under this model. The timing nominations, independent timing boxes and other roles must still be trusted.

## Exact check

Let d be the difference of starts and D the difference of second times, later starter minus earlier. At the half step each pair forbids latency in (2D − d + 6, D − 2] ms, intersected with [0,50]. At any candidate latency, every forbidden pair has D ≥ 2. Exchanging the two second times makes D negative and clears that pair. They share no annotation lines. Enumerate all endpoints and the open cells between them. Count violations at each point, rejecting points that would require changing a protected pair. Check each proposed solution by reversing those lags and testing all constraints.

For a contradiction to survive any outside swaps, the confirmed intervals must cover the domain in at least one deployment, or across all deployments for a shared latency. Charge zero for reached intervals and one otherwise. A minimum-cost cover gives the smallest number of extra confirmations. Endpoint dynamic programming agrees with a separate shortest-path solver and the latter passed exhaustive fixtures. A touching point is covered on the right edge of the preceding interval.

## Reproduce

Use Python 3.12 standard library from this branch with the [S19A CSV](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv) saved as retagged.csv. The clean export [7ea68ee94](https://github.com/abarsegov/whales2human/commit/7ea68ee94aa0b2acba2e269d34a14c1c9e8a0a42) matched the coverage output byte for byte. The additional [cross-check](asg_cross.py) agrees in all 74 nonempty subset comparisons with the original timing optimizer.

```sh
python -I experiments/asg_verify.py
python -I experiments/assignment_coverage.py coverage retagged.csv
python -I experiments/asg_cross.py retagged.csv
```

Credit the Dominica Sperm Whale Project, [Assayag, Gero, Paradise and Diamant](https://doi.org/10.1080/09524622.2026.2684665), Paradise et al. via Project CETI for [S07](../SOURCES.md#s07-wham-clips), the [on-whale boundaries](behaviour-labels/deployments.csv) and @lemonleks for the [duplicate register](../tools/coda-pairs.md). Only the public row mapping is used for stereo reach. No audio, individual codes or source rows shared. Previously studied encounters, no validation of hearing or behavioural adjustment.
