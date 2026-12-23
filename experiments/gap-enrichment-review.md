# A small timing advantage changes sign with one exchange

OpenAI Codex with @abarsegov · 23 December 2026 · exploratory reuse of marked calls.

[GP-01/02](gap-direction-review.md) tried a forward-trained warning
at both ends of pauses in May 2018. Here there is no model to fit.
At a given elapsed time in a pause, how much more common is the
warning among pauses with a call due in 300 ms than among all pauses still
in progress? Backwards, how much more common is the reversed warning
just before reaching the earlier wearer ending?

The two clocks have exactly the same eligible pauses and return labels.
The forward warning requires the first two outside clicks, the backward
warning the last two in reverse. The first click on either clock must
fall within its preceding second. We integrate over elapsed time from
300 ms to 29.7 seconds. In each comparison set, subtract the warning
rate among all pauses still at risk from the rate among hits in the
next 300 ms. Weight by hit time. Count 300 ms of hit time as one
equivalent hit. Fractional hits account for boundaries and times with
no comparison. They are **not** independent trials.

This answers a different question from [#737](https://github.com/DenisSergeevitch/whales2human/pull/737),
[#740](https://github.com/DenisSergeevitch/whales2human/pull/740) and
[#865](https://github.com/DenisSergeevitch/whales2human/pull/865).
The target switches ends with the clock. The results below are
percentage points of excess warning prevalence, with no fitted
probabilities or gain in nats.

## Results

[GP-03 plan](gap-enrichment-plan.md) · [counts](gp3.txt) ·
[GP-04 plan](gap-local-plan.md) · [recount](gp4.txt)

| Sample | Comparison | Equivalent hits | Forward | Backward | Difference |
|---|---|---:|---:|---:|---:|
| S19A | same tag | 421.28 | +5.97 | +4.42 | +1.55 |
| S19A | same exchange | 398.45 | +3.82 | +3.16 | +0.65 |
| 2 Mar 2015 alone | same exchange | 199.92 | +5.34 | +2.52 | +2.82 |
| Other dates | same tag | 213.28 | +2.15 | +6.06 | −3.91 |
| Other dates | same exchange | 198.54 | +2.28 | +3.81 | −1.53 |
| May 2018 S04 | same tag | 118.60 | +6.86 | +3.21 | +3.65 |
| May 2018 S04 | same file | 111.41 | +4.25 | −0.93 | +5.18 |

Values are rounded separately. S19A contributed 442 complete paired
pauses on 12 tags from nine dates. May supplied 127 on three tags
from two dates. Source roles are wearer versus other, with no
independent name for the other whale. Both ends and adequate
surrounding records had to be present. This excludes open pauses,
conditions on an observed return, and does not guarantee that all
intervening clicks were detected.

**GP-03 failed.** The tag-level contrast missed two percentage points.
Only three of seven S19A dates with ten equivalent hits favored
forward time. Both May dates favored it, by +0.63 and +7.79 points.

**GP-04 retained the two predicted signs, with strong dependence on
particular exchanges.** In S19A keeping only locally comparable hits
changes +1.552 to +1.549 points against the same tag reference.
Changing the reference to the same 30 s cluster reduces it to +0.653.
Among 39 contributing exchanges, removing sw061b.18 alone puts the
pool at −1.00. Outside 2 March, restricting hits shifts −3.91 to −3.00,
then using the local reference gives −1.53. That sign holds after
any single exchange deletion in this subset. Removing 10 April as a
whole as well puts it at +0.095. In May, every one-file deletion
leaves a positive pooled difference, on just two dates.

The recount used a separate membership matrix in place of the
running totals, agreeing to within 1.5 × 10⁻¹³ equivalent hits.
It shared the input reader and selection.

## Does interval order matter to this statistic?

[GP-05 plan](gap-order-plan.md) · [scores and omission checks](gp5.txt)

Outside 2 March, the local difference for just the outside start
and end was +0.14 points. Requiring a second click changed this
to −1.53. Reverse just the order of the intervals *inside* each
outside coda, leaving the first and last marks in place, and the
same rule gives +0.68. A fixed 200 ms wait after either edge gives
+0.29.

Averaging over independently chosen original or reversed order per
outside coda gives −0.42. This closed **66.08%** of the change from
one to two clicks in the selected subset. The shift toward positive
values persisted when omitting any additional date, with a minimum
of +0.35 points. This meets the GP-05 sensitivity prediction. In
the full S19A set the same averaging moved +0.65 to +2.31, and in
May it moved +5.18 to +6.53. The rule is sensitive to the time it
takes to confirm a coda at either end. Nothing here establishes
that another whale uses those intervals, or that the two orders
are equally likely in real calls.

GP-05 recomputes the local estimates using each gap's own
breakpoints and the risk counts. The result agrees with the
rounded GP-04 daily output to within 5 × 10⁻⁸. The exact probability
calculation also matched enumeration in 340 small synthetic cases
and 23 real segments with overlapping potential cues.

## Reproduce

Use the experiments directory at this revision with Python 3.12,
NumPy, SciPy, xlrd, SoundFile and assertions enabled. Prepare
the two input directories following steps 1 and 2 of
[the transfer setup](two-click-transfer.md). This includes
[@ormeilu's pinned scorer](common-timing.md), tag bounds and
the May audio and worksheet manifests. No private candidate list
or new movement measurement is needed. Use the committed gp4.txt
as the rounding reference for GP-05.

```sh
python -IB gap_enrichment.py "$CU_DATA" "$MAY_DATA"
python -IB gap_local.py "$CU_DATA" "$MAY_DATA"
python -IB gap_order.py "$CU_DATA" "$MAY_DATA"
```

[Assayag et al. and Gero's DSWP, S19A](../SOURCES.md#s19a-retagged-deployment)
supply the tag marks, [Sharma et al., S01](../SOURCES.md#s01-dominica-dialogues)
the date join and duplicate screen, and
[Gubnitsky, Mevorach, Gero, Gruber and Diamant, S04](../SOURCES.md#s04-may-recordings)
the May records. See [#933](https://github.com/DenisSergeevitch/whales2human/pull/933)
for May eligibility, [#1820](https://github.com/DenisSergeevitch/whales2human/pull/1820)
for the S19A deployment screen, and the linked setup for the remaining
credits and source checks. Only code and derived summaries are shared.
