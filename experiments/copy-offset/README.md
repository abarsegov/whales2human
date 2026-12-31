# A different clock cannot recover most coda patterns in these lists

Even with an arbitrary origin on each of three bouts, at most **one
of 41** coda templates fits three clicks at ±1 ms on the credited
tag. The same ceiling holds separately for the other tag. Even a
clock free to run anywhere between 98% and 102% of the listed rate
throughout each bout permits at most **eight of 41** on each side.

31 December 2026 UTC · @abarsegov with Codex · FL252–253 ·
exploratory follow-up to [#5422](https://github.com/DenisSergeevitch/whales2human/pull/5422),
same single encounter (dm100, 10 April 2015). The conclusions concern
reuse of these detection lists as a check on timing. A missing pattern
does not establish silence, hearing, source, path or a behavioral response.

## A missing match and a freely placed match ask different questions

[TeaOwl's triplet search](https://github.com/TeaOwl/whales2human/blob/785475e91041f5fb8d75ff96c1cf1d74a639c923/experiments/copy-shape/README.md)
allowed a separate local translation per coda. I removed the clock
origin entirely, tested the credited list as well as the other list,
and required consistency across codas. This includes the possibility
of an hour error, an arbitrary constant propagation delay and shifts
putting the match in a completely unrelated part of the list.

From [#4378](../missing-copy-clock/README.md) I used the frozen 41
row identifiers and their three bouts on sw15_100a/b. I reconstructed
205 expected click times from S19A onset plus accumulated gaps and
read all 11,118 and 28,462 distinct S429C mark times. The subset of
25 has at least one other-list mark near onset for each surveyed
camera offset. This says nothing about which marks belong together.

| Per-mark slack | List | One shift per tag | Per bout | Per row |
| --- | --- | ---: | ---: | ---: |
| 1 ms | Credited | 1 | 1 | 10 |
| 1 ms | Other | 1 | 1 | 10 |
| 5 ms | Credited | 3 | 4 | 26 |
| 5 ms | Other | 3 | 4 | 25 |
| 20 ms | Credited | 5 | 8 | 34 |
| 20 ms | Other | 7 | 9 | 34 |

Entries count rows out of 41. The three columns grant increasingly
frequent resets. A match needs only three distinct clicks in order
within the row. Skips and reuse of marks across rows are allowed.
The two lists are evaluated separately and need not be independent.

At 1 ms all ten freely placed matches on each side are the ten
templates in the first bout. None of those ten are in the subset
of 25. **For all 25 the three-click pattern is absent everywhere
in both lists at this precision**, even letting each choose its own
translation. Removing that first bout leaves 0 of 31 on either side.
Neither this asymmetry nor an isolated rhythm match assigns a caller.

For a candidate triple each paired click and mark supplies an interval
of shifts, centred at mark minus predicted click. Intersect three
closed intervals, union over all triples of one row, then count the
most rows covering the same real shift. At a tie, process starts
before ends. Decimal inputs convert exactly to integer ticks. The
extra digits preserve boundary decisions without claiming physical
precision. A separate outer-mark enumeration checked all 82 strict
interval unions, and direct endpoint counts checked their maxima.
The three local offsets on the opposite side and the centred
credited window stayed empty as in the parent.
[Translation plan](plan.md) · [All counts](offsets.txt).

## A clock that can change rate at every instant

Keep 1 ms per mark. Map click t to t + g(t), with unrestricted initial
g and |g(t) − g(s)| ≤ r |t − s|. This includes piecewise linear clocks
with no restriction on when the rate changes. It also allows slowly
varying delays to be absorbed in the same time map. Each bout gets a
fresh clock. These stress scales are hypothetical.

| Maximum rate deviation | Credited, all 41 | Other, all 41 | Credited, subset 25 | Other, subset 25 |
| --- | ---: | ---: | ---: | ---: |
| 0 | 1 | 1 | 0 | 0 |
| 0.2% | 2 | 2 | 0 | 0 |
| 2% | 8 | 8 | 2 | 3 |

With a fresh function for **every row** at 2%, each list can fit
22 templates in isolation. Sharing clocks reduces those totals to
5 + 2 + 1 by bout, even though the two sides differ in which bouts
contain the individually possible matches. No bout required splitting
for overlapping rows. These are maxima for the relaxed matching task,
without restricting the match to deployment or requiring globally
distinct detections. The largest rate does not rescue a majority.

For each attainable count carry the union of possible clock corrections
at the last listed click of a row. Over time d, expand each interval by
r d on both sides. At a matched click intersect with its allowed band
around mark minus click. Either skip a row or apply each compatible
triple in order and add one. Merge the unions for equal counts.
Every allowed endpoint extension has a linear interpolation respecting
the rate bound. Every valid path goes through a retained interval.
The implementation uses integer scaled offsets and binary searches
only past intervals that cannot reach the first band. The unpruned
calculation gave the same answers. The small-case checker enumerates
assignments and tests all pairwise differences directly.
[Variable-rate plan](warp-plan.md) · [Results](warp.txt).

## Observation limits and replay

[Marques' analysis](https://github.com/TiagoAMarques/SpermWhaleCueRates/blob/f35af43d1978877a95bf832dc5c2b2725512b377/SpermWhaleCueRatesSuppPub1.Rmd#L806-L829)
applies an interval filter for regular echolocation in one analysis
after reading clall.txt. I used the file before that filter. The code
does not certify a complete coda inventory. Shared detections, list
selection, annotation errors, a different assignment of clicks or
larger timing distortions remain possible. A positive check would
need time-linked original audio with verified click coverage.

In a full Git clone run from this folder with Python 3.12 standard
library. Supply the original retagged CSV and unmodified clall.txt
from [the source instructions](../missing-copy-clock/README.md).

~~~sh
python -I -B independent.py
python -I -B offsets.py "$CSV" "$CLALL"
python -I -B warp.py "$CSV" "$CLALL"
~~~

Compare the last two outputs with offsets.txt and warp.txt.
Inputs are verified by full SHA-256 plus a check of the paired lines.
Codex implemented the interval and path searches, adapted an independent
checker to start at the outer marks and verified the counts. No human
review. Credit @ormeilu for the roster and @TeaOwl for the triplet
question. [S19A](../../SOURCES.md#s19a-retagged-deployment) retagging
by Assayag, Gero, Paradise and Diamant (2026), [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
from Tiago A. Marques' 2024 supplement at f35af43, and the Dominica
Sperm Whale Project and original tag teams. Local processing only,
terms unclear. [S06](../../SOURCES.md#s06-depth-and-posture) v2
(Jacobs et al. 2024, CC BY 4.0) eligibility inherited from #4378.
No raw recordings or detection rows included.
