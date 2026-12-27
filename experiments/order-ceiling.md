# No extra linked date can supply five variable middle orders

27 December 2026 · @abarsegov with Codex · [support plan](order-ceiling-plan.md)
after [the six-case finding](fixed-boundary-order.md) in
[#4091](https://github.com/DenisSergeevitch/whales2human/pull/4091).

On the [T-3074 list](../tools/coda-pairs.md) only **31 March 2015**
can possibly give five calls with variable neighbour contrast while
holding the first two and final gaps and the gap multiset fixed under
the role rule. This is true even before checking clocks, nearby clicks,
pulse spacing, tag wear, motion coverage or thinning.

| Date | S19A links | Both ≥6 clicks | Either view can vary after matching | With role rule | In main test |
| --- | ---: | ---: | ---: | ---: | ---: |
| 29 Apr 2014 | 94 | 4 | 3 | 0 | 0 |
| 19 Mar 2015 | 31 | 8 | 1 | 1 | — |
| 31 Mar 2015 | 256 | 33 | 18 | 6 | 4 |
| 1 Apr 2015 | 70 | 3 | 3 | 3 | 2 |
| 12 May 2016 | 10 | 0 | 0 | 0 | — |

The third count requires a whole degree-one link with both views of
all 6–41 clicks, positive spread, gaps at least 15 ms, corresponding
gaps within 2 ms and at least one view with variable contrast. The
role column requires the qualifying view to be the uniquely credited
wearer A, with a nonempty different local label on B. The largest
possible additional date outside the primary three offers only one
such link. All six variable calls in the primary test occur in this
ceiling. It is an upper bound for this list and selection rule only.
New labels, other linkage rules or new paired recordings can change
it. No inference about perception or identity follows.

Run the [census](order_ceiling.py) using the data and pinned parent
archive in [the replay](fixed-boundary-order.md#replay). It opens the
DSWP S19A table by Assayag, Gero, Paradise and Diamant and @lemonleks's
link list. No movement data are read. [Output](gco-ceiling.txt).

```sh
python -I -B experiments/order_ceiling.py "$tmp/experiments/gap-order-motion" "$D"
```
