# Fifteen gaps contain another complete 5R1, ten have reciprocal views

31 December 2026 UTC · @abarsegov with Codex · exploratory support audit
for [#5399](https://github.com/DenisSergeevitch/whales2human/pull/5399).
[Eligibility plan](plan.md) · [counts](support.txt) · [second-view plan](views-plan.md)
· [counterparts](views.txt) · [overlap plan](overlap-plan.md) · [reconciliation](overlap.txt).

Could the shape of a call on another role help predict the next
wearer call's shape, beyond the wearer's own recent shape? We held the
annotated form fixed at five-click 5R1 throughout. **We stopped before
estimating a shape effect.** The design required at least six dates
with two or more opportunities each and at least 24 opportunities on
those dates. The archive provides two such dates.

## Who could have supplied a cue?

Rebuilding the 93 edges on eight dates from #5399, we looked inside
the open interval from one wearer coda's end to the next one's start.
An opportunity is an edge containing a complete other-labelled 5R1
from the same recording and bout. One qualifying middle call is enough to count an edge, regardless of
how many additional calls were listed. We retained
all wearer rows as adjacency barriers and used the same quality filters
on the three calls. One tag per date, no combination across views.

| Filter | All edges | Dates with ≥2 | Edges on those dates |
| --- | ---: | ---: | ---: |
| Original wearer comparison | 93 | 8 | 93 |
| Complete intervening 5R1 | 15 | 2 | 15 |
| Any clean intervening five-click type | 20 | 2 | 17 |
| Allow shared clicks, 5R1 | 17 | 2 | 17 |
| Drop minute-block rule, 5R1 | 17 | 2 | 16 |
| Drop block rule, take even an overlapping or flagged 5R1 start | 24 | 4 | 24 |

Each row starts from the original design with the indicated change.
The best choice of one tag on each date gives the same totals.
The shared-click relaxation also reproduces the parent 112 edges
on nine dates. The last row is deliberately permissive. An onset
alone cannot establish that a cue was available before the next call.

## Multiple views and repeated use

Of 15 gaps, 14 contain exactly one intervening listed start in the
group. There are 16 qualifying middle marks. On 1 April 2015 there
are 13 gaps, on 7 April two. At most eight can be used without sharing
a coda. Ten have direct [T-3074](../../tools/coda-pairs.md) links for
all three codas to the same second tag. In each, the middle coda
has wearer status on the other view and the two flanking calls have
the same nonwearer role there. These ten are all on 1 April and
permit just five disjoint triples. A link connects views of one event.
No independent source localization, verified hearing, pressure
attachment check for the primary panel or new encounter is implied.

## Does the older, larger table supply the missing days?

The two sets of 75 in [#3390](https://github.com/DenisSergeevitch/whales2human/pull/3390)
overlap on **68 exact source triples**. One requires three named
five-click types. The other requires repeated cells with equal middle
and final click counts. Both contain exactly the same 17 all-5R1
triples. These contribute 14, two and one on 1, 7 and 10 April 2015.
The last date contributes only a singleton. The parent reconstruction
gave 155 before exclusions and 145 after, with 79 middle-type and
114 previous-type matches.

Eleven source triples appear in both the new and old designs. Of the
four current gaps missing from the older audit, three fail its final
half-second screen and one has a competing wearer assignment under
its 2 ms rule. Of six older fixed-form triples missing here, four
use a different tag view, one fails the quality check and one misses
the minute-block requirement. These are differences of eligibility.
Do not add the counts. The missing evidence is additional dates with
repeated, source-checked, complete intervening calls. Conditioning
on the target form also excludes any response through changing form.

## Replay

Use a Git clone containing 78a081996c67239df27178f3bed317eab64bed8d,
Python 3.12.14 standard library, assertions enabled. From this folder
with CSV pointing to the original S19A table run

```sh
python -I -B oracle.py
for name in support views overlap
do
  python -I -B "$name.py" "$CSV" > "$name.out"
  diff -u "$name.txt" "$name.out"
done
```

Codex implemented the extraction, older eligibility reconstruction
and direct-link check. A separate agent wrote the middle-first verifier
for the joins. Both passes use the same eligibility labels. Exhaustive
subset search checks the maximum against earliest-finish selection.
Input pins in [support.py](support.py) and [overlap.py](overlap.py)
check [copy links](../../tools/coda-pairs.csv), [shared marks](../../tools/shared-clicks.csv),
[row faults](../s19a-rows/rows.csv), [deployment limits](../behaviour-labels/deployments.csv)
and [S19A](../../SOURCES.md#s19a-retagged-deployment) by Assayag, Gero,
Paradise and Diamant using Dominica Sperm Whale Project recordings.
Separate terms for the retagged CSV are unclear. Only code and
aggregates here. Days and individuals can repeat across prior work.
