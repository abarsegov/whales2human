# Second plan: the same question, with whales told apart by their pulses

> **Correction, 26 December 2026, 21:31 UTC, after the score.** **This is no test.** All 634 pairs had been compared before, by [T-2311](../../discoveries/own-course.md) and its [second look](../../discoveries/gulf-second-look.md) ([output](overlap.txt)). Their planned rule wants 0.5 ms between two whales, counts each whale once and draws weeks, and its intervals for the course of another whale reach 0: -0.14 to 0.67 once widened, and -0.09 to 0.52. So the result here is another way to count known pairs. Below nothing is changed.

@abarsegov, with a Claude Code agent. Written on 26 December 2026, 21:21 UTC, before the likeness of any pair chosen this way was looked at.

## Why

The [first plan](plan.md) took whales too far apart to be one. By its rule the way lasts beyond one whale: [+0.23 (0.05 to 0.40)](score.txt). Then [our own attack](attacks.txt) found a weak point. Where another whale of the second recording can be the first one, so that the pair is surely two, only +0.12 (-0.14 to 0.34) is left. Where none can, it is +0.36 (0.17 to 0.53). **That is what one whale taken for two by a wrong distance would look like.**

There is a second mark that knows nothing of distances. A click is a series of pulses, and their spacing grows with the body and stays with the whale. For these whales it was [measured on 23 December](https://github.com/DenisSergeevitch/whales2human/blob/main/discoveries/own-pace.md), for a question about the pace.

## Counted before, nothing about the way of any whale ([output](marks-count.txt))

| Pairs with two clear spacings | One spacing | Two |
| --- | ---: | ---: |
| Heard together, so surely two whales | 5 (6%) | 76 |
| **Too far apart to be one, the pairs of the first test** | **9 (5%)** | 161 |
| Of these the suspicious ones, where no other whale can be the first or the second | 6 (11%) | 50 |
| Can be one whale by place | 296 (39%) | 458 |

So the distances do not seem to make two whales of one. The spacing is clear for less than half of the whales, mostly large males, so this speaks for them.

## The test

- **Two whales:** spacings more than 0.3 ms apart, with no trace of the other's in either. That is the rule of [who.py](../who/who.py), fixed for the older question. No distance is used
- Everything else as in the first plan: one recorder, two recordings, 0.2 to 1.5 hours, 12 degrees apart or more, the same likeness and stretches. 634 pairs on 47 dates, worth 16.1. 554 of them are from Jordan Basin
- 161 of the pairs were in the first test too, so the two are not independent. The other 473 were counted there among those that "can be one whale", +0.35 for all 3,045 of them

**Rule:** THE WAY LASTS BEYOND ONE WHALE if the lower end of the 95% interval is above 0 and strangers are as alike in at most 2.5% of tries. If not: NOT CONFIRMED, and then the first result is not claimed either.

**Power** ([made-up ways](marks-power.txt), 200 seas each): 94% if 60% of the whales keep one way for the encounter, which is about as alike as the real ones, 58% at 45%, 2% at none.

**Without a vote:** one whale by its spacing, hours in three parts, places, bearings, both marks together, without the heaviest stretch, weeks from each weekday. [marks.py](marks.py), `score`, once.
