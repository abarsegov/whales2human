# Two scattered exclusions can change the 1.4 km guarantee

[Plan](https://github.com/abarsegov/whales2human/blob/aa8b23a2b136e688298630f56324a33ffa5003a8/experiments/range-scattered-plan.md) · [Output](range-scattered-output.txt) · [Original conditional bounds](range-refit.md). This stress test follows [#1349](https://github.com/DenisSergeevitch/whales2human/pull/1349) and the third-source problem in [#1370](https://github.com/DenisSergeevitch/whales2human/pull/1370).

Allowing either wearer to be first does not account for a click from a third whale. I removed entire suspect stretches from both the clock fit and the horizontal range calculation. I kept the original groups and reference midpoint of the 50 stretches, with no maker cue. No extra path errors were added here.

| Test | Single removals | Two removals |
| --- | ---: | ---: |
| Cases | 50 | 1,225 |
| Original grid permits a span under 2 km | 2 | 98 |
| Smallest span on that grid | 1470.990 m | 1403.753 m |
| A continuous clock permits a span under 1.4 km | No | Yes, 1398.755 m example |
| Every continuous fit still requires at least 1 km | Yes | Yes |

The pair giving the smallest **grid** result lies in different blocks and cannot fit within a single sliding hour. The continuous example is a strict feasible witness, checked with a separate scalar distance calculation. Its shortfall is just 1.245 m. It would still round to 1.4 km. This is a distinction about a literal lower bound under scattered exclusions. The original single-block and one-hour guarantees stand.

The grid counts need not exhaust the affected cases. The 1 km check covered all 718 feasible sign regions across single deletions and 18,024 across pairs with no unresolved case. These numbers say how the result depends on a few matches. They do not identify a third whale or show that any stretch is bad. Altered matching, more contamination, delay measurement errors and dive synchrony are outside this check.

Run in the same folder with the [same local inputs](range-refit.md#replay-and-provenance). No event times are exported.

```sh
python -I -B range_scattered.py "$M" "$D/clall.txt"
```
