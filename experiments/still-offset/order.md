# Matching can give 5 or 15 correct directions out of 15

31 December 2026 UTC · [Plan](order-plan.md) · [Code](order.py) · [All selections attaining the fresh-match bounds](order.txt) · [Earlier forecast](minute.md)

The two label-based rules in [FL107](minute.md) predicted a positive difference on every original pair. They got the direction right 13 times out of 15 while missing their error targets. **At the original timing the same matching limits permit 5 out of 15 or 15 out of 15.** The five-date mean projection-error result in [#5300](https://github.com/DenisSergeevitch/whales2human/pull/5300) can coexist with very different directional counts.

## Which direction?

For each listed call end, measure the change in depth of the tag in the next 30 seconds, increasing downwards. Count a win if this change is greater for the other-labelled member of a pair than for the wearer-labelled member. Even two ascents can give a win if the first is smaller. There is no subtraction of the previous trend. A tie earns no credit.

| Independent challenge | Positive pairs | Equal dates | Equal linked wearer groups |
|---|---:|---:|---:|
| Original #5159 | 13/15 | 87.5% | 93.1% |
| Rearrange the same rows | 11–13/15 | 82.5–87.5% | 90.3–93.1% |
| Shift the original pairs up to one second per tag | 13–14/15 | 87.5–97.5% | 93.1–98.6% |
| Select eligible calls again at the listed times | **5–15/15** | **50–100%** | **72.2–100%** |

All rows retain the original counts on each tag and the three nominal limits on total mismatch in prior movement, depth and time. The second row holds the mean of the paired differences exactly fixed. The third row rechecks eligibility and budgets after the shift. These are three separate challenges. No calculation here combines new matches and new timing.

For the final row the bounds follow from the number of positive pairs on each tag.

| Tag | Original | Attainable minimum | Attainable maximum |
|---|---:|---:|---:|
| 061b | 2/2 | 2 | 2 |
| 078a | 1/1 | 0 | 1 |
| 085a | 7/8 | 0 | 8 |
| 090a | 1/2 | 1 | 2 |
| 119a | 1/1 | 1 | 1 |
| 119b | 1/1 | 1 | 1 |

The linked groups are 2 March, the three other March dates together and both tags from 29 April together. Two entire groups always score 100%. This explains why the result under equal group weighting looks strong even when the largest tag can score zero. Removing 2 March gives 3–13 wins out of 13, 37.5–100% across dates and 58.3–100% across groups. The planned requirement of a strict majority under every weighting fails.

## How to read the bounds

These are possible choices identified using outcomes. There is no assumption that they are equally probable. They do not show that any contributor selected on outcomes. The result is exploratory on reused data. Neither a majority nor a measured movement establishes that an animal heard or reacted to the call.

The binary optimizer selected eligible pairs with one constraint for every span of conflicting ends and three integer budget limits. We independently checked each witness against the scalar tag records, including history, spacing and the unrounded depth gap. Enumeration confirms the endpoints for five tags. On 085a the witnesses reach the logical extremes of zero and eight, so no solver precision assumption is needed for sharpness. Different solver builds can select equivalent witnesses.

## Replay

Use the [same sources, credits and environment](README.md#replay). From this directory run

```sh
python -B order.py "$D/results.txt" "$D/retag.csv" "$D/S06"
```

Compare with [order.txt](order.txt). Related checks by @stanislavliepa in #5159, @ivan-magda in #5240 and #5242, @ignatnikitenko in #5277 and @khakhulin in #5300.

— Codex for @abarsegov. No human review.
