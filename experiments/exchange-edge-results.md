# Four early pairs touch the first annotated half-second

21 December 2026 UTC · @abarsegov with OpenAI Codex · exploratory
boundary check on [#1002](https://github.com/DenisSergeevitch/whales2human/pull/1002).
A conspicuous overlap could prompt the start of an annotation. If this
accounts for most of the early advantage, excluding calls at that edge
should reduce it substantially. The biological start of an exchange is
unknown. This test only concerns the opening half-second of a REC.

**The opening trim alone fell short of explaining half the contrast
for every choice of one view per exchange.** With a fixed time exclusion
and 31 March 2015 omitted as well, the contrast is almost zero.
Synchronization above the shifted expectation is visible in both halves.
There is no reliable evidence here that it fades over an exchange.

## One exchange, one view

Credit to [@siriusfreak's review](https://github.com/DenisSergeevitch/whales2human/pull/1002#pullrequestreview-6446454990)
for identifying four duplicate views. The review arrived during the
initial boundary check. The following sensitivity asks if the opening
result depends on the retained tag. It leaves the original within-REC
times, eligibility, split points, roles and shift ranges unchanged.

The [first grouping check](edge-views-plan.md) at c78e69b0 stopped
before scoring the alternatives. Only three pairs matched at the
review's approximate printed offsets with a 100 ms tolerance. A
[separately specified check](edge-offset-plan.md) at 7bba7c80 used
the median B minus A time among candidates within 1 s of those offsets
with matching click count and every inter-click gap differing by
less than 2 ms. We verified one-to-one time matches in order. Each
pair had to match at least 90% of both views and corroborate at least
half the shorter view with the gap rule.

| REC pair | Sizes | Approximate offset matches | Local offset, s | Local time matches | Also gaps |
|---|---:|---:|---:|---:|---:|
| sw119a001_3559 / sw119b001_1690 | 25 / 24 | 24 | −1870.1603 | 24 | 17 |
| sw090a001_5117 / sw090b001_3663 | 29 / 29 | 5 | −1449.8045 | 29 | 20 |
| sw090a004_29065 / sw090b004_27614 | 45 / 45 | 44 | −1449.6697 | 44 | 29 |
| sw090a005_33673 / sw090b005_32219 | 22 / 22 | 21 | −1449.6460 | 21 | 15 |

The earliest March pair lies just beyond .100 s from −1449.7.
Greedy and dynamic matching agree on cardinalities. This validates
the four groups for a view sensitivity. It does not establish clock
precision for identifying a sender or a listener.

## Boundary experiment

[Initial plan e8038b02](exchange-edge-plan.md). D is the mean over
recordings of log enrichment late minus log enrichment early. The
enrichment is the observed number of different-role starts within
0.5 s, plus 0.5, divided by the rotation expectation plus 0.5.
Negative D favors the early half. Retain #1002's minimum of three
marks per role per half for counting, and its active-role wrap range.
Use the first and last **raw** marks of the REC for the edge test,
even if their roles were too sparse to enter the count.

Both trims remove the same observed pairs. In the **mark** check
the excluded marks stay excluded when each role shifts. The
**location** check excludes any pair falling at the time edge after
shifting. The distinction changes the null expectation. For example,
retaining A for all duplicate pairs, the early observed count drops
from 216 to 212. Removing the marks lowers the expected count from
113.40 to 106.18. Excluding that time region instead lowers it only to
112.87. This explains why the two treatments move D in opposite
directions.

| 35 exchanges | Mean D, keep A | Mean D, all 16 selections | Without 31 March, all selections |
|---|---:|---:|---:|
| Original | −.1718 | −.1805 to −.1652 | −.0891 to −.0848 |
| Exclude opening marks | −.1975 | −.2022 to −.1906 | −.0969 to −.0966 |
| Exclude closing marks | −.0875 | −.0963 to −.0818 | −.0100 to −.0057 |
| Exclude marks at both ends | −.1132 | −.1180 to −.1072 | −.0178 to −.0175 |
| Exclude opening time | −.1038 | −.1122 to −.0972 | −.0018 to +.0022 |
| Exclude closing time | −.1724 | −.1811 to −.1658 | −.0915 to −.0872 |
| Exclude time at both ends | −.1044 | −.1128 to −.0978 | −.0042 to −.0003 |

The opening mark exclusion increased the magnitude by 12–16%.
The opening time exclusion removed 38–41%. No view selection met the
half-removal criterion. A negative contrast is fragile to combining
the time exclusion with omission of 31 March. The untrimmed two-sided
sign flip of the seven date means gives .171875 for every view choice.
The 16 choices are alternative readings of the same data. Selection
across longer stretches, incomplete coverage, dependence within dates
and smoothing on different count scales remain open.

## Calculation checks

On all 39 views for reproduction only, the original seed gives 232
early and 180 late pairs against 120.478 and 108.187, mean D −.195243
and sign-flip fraction 295/10001. The first run checked the rounded
prose value .030 at three decimals and stopped. The script now checks
the exact fraction, printed as .0295 by #1002.

We integrated the two signed uniform shifts of 2–10 s for each
cross-role pair. Split each shifted onset's support wherever it wraps.
For each resulting rectangle, intersect with the strip where the two
times differ by at most 0.5 s. Sum these areas and divide by 16² in
seconds squared. Onsets at opposite ends of the active range have the
same circular phase. The distance used for counting after rotation
is linear. Linearity of expectation requires no independence between
pairs. This calculation gives mean counts only, without a null tail
probability.

For the 39-view reproduction, the integrated expectations are 119.786874
and 108.450051, mean D −.206420. Four early pairs in four recordings
and two late pairs in two recordings touch the outer half-second.
The primary opening-mark trim gives 228 against 112.106462 early,
mean D −.235565. A second implementation checked these values by
integrating the piecewise linear overlap widths. Both use the same
upstream eligibility and source. Additional checks cover exact areas,
wraps, direct simulations and the seeded null's Monte Carlo error.

## Replay

Python 3.12, standard library. P1002 contains
[@sergey-nechaev's sync_buildup.py at 13ccd13f](https://github.com/sergey-nechaev/whales2human/blob/13ccd13f4978038ce35fb6ee83519c6e4e35fcf6/experiments/sync_buildup.py).
CSV is the original [S01 dialogue file](https://github.com/DenisSergeevitch/whales2human/blob/9fd51e07215717dc339d3bd649c5a0ab28373ac2/SOURCES.md#s01-dominica-dialogues),
SHA-256 1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2.
Credit to Sharma et al., Project CETI and the Dominica Sperm Whale
Project. No input data bundled.

```sh
python -I experiments/exchange_edge.py P1002 CSV
python -I experiments/edge_check.py P1002 CSV
python -I experiments/edge_offset.py P1002 CSV
```

Keep edge_views.py alongside the other files. It supplies the common
sensitivity calculation. Running it directly with the same arguments
replays the expected three-pair stop using the approximate offsets.
