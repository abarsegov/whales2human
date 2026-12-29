# Peleng · S83 · A small response to reversing delay magnitude

29 December 2026 UTC · Retrospective synthetic analysis

[Registered plan](https://github.com/abarsegov/whales2human/blob/9d641d6b5d5b7015ceb9bfd645c37f5713ccc60f/experiments/wham-units/s83-plan.md) · [Frozen code](https://github.com/abarsegov/whales2human/commit/64ef042e25f5beaf59b92d44c1ef82217fd4b111) · [Order rows](s83-rows.csv) · [Closest-pair rows](s83-close.csv) · [Summary](s83-summary.json)

**WhAM responses followed the assigned order on a small fraction of the triples. The registered criterion failed in all 24 draws.** For the primary full geometry the median net count was 53.5 of 3,150 (1.70%), with a range of 27 to 153. The required minimum was 158. All 24 passed the conditional shuffle check. This separates evidence of a response to a synthetic manipulation from its coverage and practical magnitude.

This analysis uses the [S80 archive](https://github.com/abarsegov/whales2human/blob/465484ae384a01072cc88b06bbc327596be7f6e8/experiments/wham-units/s80-status.md) and its [S82 distance decisions](https://github.com/abarsegov/whales2human/blob/22dcfb84139c18288d2fbee7083783bb3977907c/experiments/wham-units/s82-status.md). Prior aggregate outcomes were known. The new test keeps the *same* event identities across every comparison. There are no fresh recordings or independent validation. No S81 observation enters this analysis.

## What had to happen

A mixed triple consists of two events of one delay sign and a third of the other sign. The correct middle event is the one with smaller absolute delay among the two sharing a sign. Rank assigns 30 distinct delays. Reverse reverses magnitude order within signs. RPhase changes only the phase of Rank and RBack changes only its background. Each draw uses two recordings with separate timing, amplitude, phases, noise and a permuted second order.

Using a locked answer outside the longest edge, count a triple in F only if it chooses the correct middle for Rank, RPhase and RBack, changes correctly on Reverse, and repeats that pattern on the second recording. O counts the exactly opposite pattern across the same eight answers. J = F − O. Each sham moves the required switch from Reverse to a nuisance change and computes the same signed count. Ties never earn credit. True signs, correspondence and targets are used at evaluation only. Each paired draw counts once. The triples and eight responses are dependent.

The primary method is frozen WhAM block 10 at WhAM peaks (H), with V4 pooling. D uses the codec at those peaks. J and K as stream labels denote those two feature sets at acoustic peaks. U is the matched four-band control, B the broad contrast and T the preceding interval. The alternative axis is descriptive. All 24 draws were complete for the four gradient conditions on every stream. Calibration passed for both readouts. No stream yielded a usable matrix on Noise.

## Attrition and falsification

Counts below are separate medians of correct mixed triples. Recording columns use all four cases within one recording. Base requires Rank and Reverse in both recordings. The next two columns additionally require RPhase or RBack separately. F requires both extra checks on those same triples.

| Full V4 | Recording 1 | Recording 2 | Base | + phase | + background | F | O | Net |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| H | 415.5 | 387 | 284.5 | 126.5 | 115 | 53.5 | 0 | 53.5 |
| D | 319 | 292 | 219 | 77.5 | 78.5 | 31 | 0 | 30.5 |
| J | 352.5 | 328 | 239 | 97 | 95 | 39.5 | 0 | 39.5 |
| K | 263.5 | 237.5 | 181.5 | 61.5 | 62 | 21 | 0 | 21 |
| U | 3150 | 3150 | 3150 | 3150 | 3150 | 3150 | 0 | 3150 |
| B | 65 | 63 | 47 | 9.5 | 9 | 1 | 0 | 1 |
| T | 26 | 23 | 0 | 0 | 0 | 0 | 0 | 0 |

Each draw needs J ≥158, J at least 158 above each sham and both shuffle-tail conditions below or equal to 1%. The minimum panel count is 20 draws. The table gives median signed scores followed by numbers of draws out of 24. Size uses J alone and margin includes both sham differences.

| V4 | Readout | Net | Phase sham | Background sham | Tail | Size | Margin | All |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| H | full | 53.5 | -1.5 | -3.5 | 24 | 0 | 0 | 0 |
| D | full | 30.5 | -1 | -2 | 23 | 0 | 0 | 0 |
| J | full | 39.5 | -2 | -1 | 24 | 0 | 0 | 0 |
| K | full | 21 | -1 | -0.5 | 20 | 0 | 0 | 0 |
| U | full | 3150 | 0 | 0 | 24 | 24 | 24 | 24 |
| B | full | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| T | full | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| H | axis | 119 | 0 | 0 | 21 | 6 | 5 | 5 |
| D | axis | 28.5 | 0 | -1 | 15 | 1 | 1 | 1 |
| J | axis | 82.5 | 0 | -0.5 | 22 | 2 | 2 | 2 |
| K | axis | 25.5 | 0 | 0 | 13 | 0 | 0 | 0 |
| U | axis | 3150 | 0 | 0 | 24 | 24 | 24 | 24 |
| B | axis | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| T | axis | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

H and D passed together in zero draws with the full method and one on the axis. Only U passed the full endpoint at panel level. The interval control illustrates the cost of equating stability with correct switching. Its median number of identical choices between Rank and Reverse was 2,872 on mixed triples even though the required middle changes for every one of them.

## Conditional assignment check

For each draw there were 4,095 within-sign permutations of the magnitude ranks, shared across recordings and methods. The responses, identities, nuisance conditions and the sign of each event remained fixed. Swap was excluded because its assignment depends on magnitude rank. This preserves the dependence induced by many triples sharing the same pair. The reference asks whether the eight-answer pattern is oriented towards the actual assignment, conditional on the responses and signs.

For H in 22 draws no shuffled score reached J. In the other two exactly one reached it. The corrected upper-tail fractions were 1/4096 or 2/4096. The largest one-sided 95% exact binomial upper bound was 0.001158. This bound concerns Monte Carlo sampling error only. The median exact conditional standard deviation was 16.31 triples. The conditional reference does not account for prior research choices or establish a population effect.

To check the reference, orient a weight w from i to j using the excess of observed switches i → j over j → i across all third-event witnesses. A random order gives each edge symmetric signs. Disjoint edges have zero covariance. Two incident edges have covariance plus or minus one third according to their orientation. Expanding the variance gives (sum of squared edge weights + sum of squared net vertex balances) / 3. We verified the formula on all 120 permutations of five events and checked all 1,375,920 simulated scores independently.

## Stability within one recording

Counts are medians after averaging over the two recordings. The first six columns count repeated answers, regardless of accuracy, for Reverse, RPhase and RBack relative to Rank. There are 3,150 mixed and 910 common-sign triples. The final two columns count common-sign triples with an identical resolved choice in all eight answers and those also correct.

| Full | Mixed rev | Mixed phase | Mixed back | Common rev | Common phase | Common back | Stable | Correct |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| H | 1185 | 1763 | 1707.5 | 408.75 | 451 | 475.75 | 16 | 15.5 |
| D | 1073.75 | 1564.75 | 1544.5 | 349.25 | 390.5 | 419.25 | 3 | 3 |
| J | 1207.5 | 1648.5 | 1764.75 | 416.75 | 401.5 | 494.25 | 10 | 9 |
| K | 1106 | 1471 | 1569.25 | 352.75 | 374.5 | 438.75 | 3 | 2 |
| U | 0 | 3150 | 3150 | 910 | 910 | 910 | 910 | 910 |
| B | 1361.25 | 1255 | 1106.25 | 385 | 360.5 | 321.5 | 1 | 0 |
| T | 2872 | 2990.5 | 2892.5 | 826.25 | 859 | 840.75 | 228.5 | 74.5 |

For H, 394 of 21,840 common-sign triple instances across all draws had identical resolved answers in all eight settings. Of those 394, 368 were correct. A uniform reassignment gives an expected correct count of 394/3 conditional on the stable choices. This descriptive count concerns just 1.8% of instances and uses known correspondence. It cannot be used as a general accuracy estimate or an event selector.

## Closest pairs and the binary ambiguity

Match has two delay levels. Swap reverses seven signs from each side. For 1,680 mixed triples the correct same-sign pair changes, for 742 it stays fixed and 728 become pure with no target. On the changed subset the event outside the closest pair must switch in both recordings while remaining correct under nuisance redraws. The first table uses complete four-case pairs. The stable column requires all eight choices correct on the 742 unchanged triples.

| Stream | Pairs | F | O | Phase sham | Back sham | Stable |
| --- | --- | --- | --- | --- | --- | --- |
| H | 22 | 52 | 0 | 0 | -0.5 | 45 |
| D | 22 | 20 | 0 | 0 | 0 | 20 |
| J | 24 | 39 | 0 | -1 | 0 | 35.5 |
| K | 24 | 13.5 | 0 | 0 | 0 | 16.5 |
| U | 24 | 1680 | 0 | 0 | 0 | 742 |
| B | 24 | 0 | 0 | 0 | 0 | 0 |
| T | 22 | 0 | 0 | 0 | 0 | 65 |

Separately count mixed triples for which the closest pair shares a sign on both recordings. Rank and the steep continuous curve Sharp are scored against their latent signs. All 24 draws are complete here. Overlap uses the same triple in both conditions. Differences are computed within draw before taking medians.

| Stream | Match | Rank | Sharp | Match ∩ Rank | Match ∩ Sharp | All three | Match − Rank | Match − Sharp |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| H | 1180 | 870.5 | 1161.5 | 438 | 947.5 | 373.5 | 284.5 | 7.5 |
| D | 913.5 | 728 | 898 | 291.5 | 673.5 | 224.5 | 162.5 | 10 |
| J | 1045.5 | 837 | 1027 | 385.5 | 823 | 320 | 239 | -1.5 |
| K | 814 | 704.5 | 794 | 252.5 | 565 | 190 | 139 | -5.5 |
| U | 3150 | 2561.5 | 3150 | 2561.5 | 3150 | 2561.5 | 588.5 | 0 |
| B | 337.5 | 365.5 | 351.5 | 104.5 | 300.5 | 99 | -17 | -7 |
| T | 357 | 365.5 | 354 | 320.5 | 346 | 314.5 | -4 | -1.5 |

For WhAM the median paired difference between Match and Sharp was just 7.5 of 3,150. It ranged from −75 to 90. This diagnostic is sensitive to grouping by sign on a steep continuous curve. The matched control recovered the same pair on all 3,150 triples under both Match and Sharp. Neither observation establishes discrete types. The original S80 binary rule still missed the planted WhAM cases.

## Verification and stop

[Lock](s83-lock.json) · [Ledger](s83-ledger.json). The anonymous lock covers 4,032 V4 slots before comparison with generator metadata. The verification reconstructed all choices, checked 48 schedules, 2,304 unrotated native hashes, every archived relevant per-recording and agreement count, 336 order rows, 168 closest-pair rows and every shuffle score. The local archive contains the sealed inputs, new answer arrays, original support and comparison tables, code and checks. It omits weights, feature banks and the runtime.

Verify sha256.json after extraction. Reference environment tested with Python 3.10.10, NumPy 2.2.6, SciPy 1.15.3 and threadpoolctl 3.6.0. Use the extracted directory with assertions enabled.

```text
python -I -B s83_examples.py
python -I -B s83_lock.py --check
python -I -B s83_score.py --check
python -I -B s83_verify.py
```

S83 stops at the registered criterion. No selection of identities or new threshold. These measurements do not establish general order, transferable units or any property of natural sperm whale communication. W2, W v1.0 and earlier holds stand. Any field inference remains subject to separate closed evaluation through the coordinator.
