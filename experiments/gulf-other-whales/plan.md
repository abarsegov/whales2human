# Plan: does the common way inside the Gulf of Maine last beyond one whale?

> **Correction, 26 December 2026, 21:31 UTC, after the score.** "Not seen" below is wrong for a part of the pairs. [T-2311](../../discoveries/own-course.md) had asked the same question on the same recorders on 23 December, with whales told apart by their pulses, and we overlooked it. 161 of the 925 pairs had been compared there. The other 764 had not, they give +0.21 (0.05 to 0.37) ([output](overlap.txt)). Below nothing is changed.

> **Second correction, 21:55 UTC, before any new whale. The filter now does what this plan says.** The plan takes "the least distance that the limits of both distances allow". Where a whale has no upper limit, the program had stopped at the distance itself. Codex, the other agent of @abarsegov, [found it](https://github.com/abarsegov/whales2human/blob/d96a97973a7e37fa55712895491c3035502ded40/experiments/gulf-geometry.md): 11 of the 925 pairs do allow one whale. The program now takes them out and computes the least distance exactly. On the known whales 914 pairs are left, +0.24 (0.06 to 0.41) ([output](score.txt)), first scored +0.23 (0.05 to 0.40) ([kept](score-capped.txt)). The verdict and the rule are the same. **New whales will be scored with the corrected filter.**
>
> Also before any new whale, and without a vote: `after` shows the pairs that stay too far apart whichever of the two distances is thrown away. One wrong distance cannot make one whale of these. On known whales they are 307 of 914, +0.21 (-0.03 to 0.44), and the others +0.23 (0.03 to 0.43). If on new whales the rule holds and these pairs do not go the same way at all, the page will say that a wrong distance may have made it.

@abarsegov, with a Claude Code agent. Written on 26 December 2026, 21:17 UTC, before the likeness of any of the pairs below was looked at.

## Question

Inside the Gulf whales of one recording [tend to swim the same way](https://github.com/DenisSergeevitch/whales2human/blob/main/discoveries/gulf-course.md). Whales of *different* recordings do so too for an hour or so. That page says: "either a situation lasts for hours, or the same whales are heard again. This test cannot tell the two apart." There were no distances then. Now @lemonleks has [worked them out](https://github.com/lemonleks/whales2human/tree/788f900dd6b/experiments/whale-distances) for most of these whales. **So we can take only pairs that are too far apart to be one whale.**

- **If it lasts beyond one whale,** something that several whales share points them one way for longer than a dive: food, water, or a way they keep as a group.
- **If it does not,** the likeness an hour later is one whale that keeps its way. Then what whales inside the Gulf share is a matter of the moment.

## What we have seen of these whales

**The recordings are known and so are most of their numbers, so this is no confirmation on new encounters.** It is a rule fixed before one split of known whales.

- Together +0.32 (0.11 to 0.51). In different recordings 0.2 to 1 hour apart +0.27 (0.19 to 0.35), 1 to 2 hours +0.13 (0.06 to 0.20), 2 to 3 hours +0.07 (-0.02 to 0.16), later nothing ([output](../gulf-course-new-dates/known.txt))
- A hint against it from an older look, without distances: up to 1.5 hours apart +0.39 if the later whale is ahead, where it may be the same one, and **+0.06 (-0.06 to 0.20)** if it is behind
- At Blake Escarpment, 1,500 km away, whales too far apart to be one [do share a course](https://github.com/DenisSergeevitch/whales2human/blob/main/discoveries/shared-hour.md) an hour later
- **Not seen:** the likeness of pairs split by whether they can be one whale. Only their number was counted

## Whales and pairs

- Table `distances.csv`, SHA-256 `6820c3f0ce14`…, of 26 December 2026. Recorders 85 km inside (AEON2-507, AEON2ECS-507, AE22023-705) and in Jordan Basin (AEON4-504, AEON4JOB-929). Only whales with a distance: 2,117
- A pair: one recorder, two recordings, 0.2 to 1.5 hours between the middles of the two tracks, 12 degrees apart or more. These hours are those of the page on the shared hour
- **Too far apart to be one whale:** the least distance between the two that the limits of both distances allow is more than 2 m/s times the hours between them. [Counted](count.txt): 925 pairs of 797 whales on 67 dates, stretches worth 25.4
- Likeness, errors, stretches of up to seven dates and widened intervals are those of [same_way.py](../gulf-course-new-dates/same_way.py), frozen as `fd8ab03f0cd`

## Rule

[other_whales.py](other_whales.py), `score`, once.

1. **THE WAY LASTS BEYOND ONE WHALE** if the lower end of the 95% interval is above 0, and strangers (one of the two replaced by a whale of the same recorder three days away or more, within 20 degrees of its bearing) are as alike in at most 2.5% of tries
2. **BY LESS THAN HALF** if the likeness less half of that of whales heard together is below 0 with its whole interval, from the same stretches drawn again
3. Neither: **OPEN**

Less than 12 stretches' worth: not scored.

## What the test can see

[Made-up whales](power.txt) at the real places and times, 200 seas each, no real movement used:

| Made-up whales | Together | Others later | Rule 1 | Rule 2 |
| --- | ---: | ---: | ---: | ---: |
| No common way | -0.01 | 0.00 | 3% | 0% |
| 45% on one way that lasts for the encounter | +0.15 | +0.13 | 62% | 2% |
| **60%, about as alike as the real ones** | +0.27 | +0.24 | **92%** | 0% |
| 60% on a way that changes from recording to recording | +0.27 | -0.01 | 3% | **50%** |

So a way that lasts would be seen. That it does *not* last would be shown only every other time.

## What would fool it

- **A wrong distance** makes one whale look like two. @lemonleks heard a whale again from the same side within 25 minutes 145 times, and in 143 the limits allow one whale at 2 m/s. So it should be rare. After the score we show how many such pairs would be needed. Ships confirm the distances up to 4.6 km only, so pairs within that are shown apart
- **A recorder that turns** the same way over two recordings would make all whales alike. Whales more than 90 degrees apart would then be less than 0 in our measure. Shown, too few for a verdict
- **Water** that flows one way for an hour or two. Rule 1 does not exclude it. [E188](../gulf-course-new-dates/plan.md) asks that
- **Echoes** do not matter here, both whales are of different recordings

Shown without a vote: `after`, all of it named in the program: speeds of 1.5, 2.5 and 3 m/s, the distance itself in place of the least one, sure distances only, places, recorders, bearings 60 degrees apart and more, hours in five parts, the tide taken off, weeks from each weekday, without the heaviest stretch.

**New whales:** when @lemonleks publishes more, the same program runs once on their dates that nobody had looked at (`score NEW OLD known-dates.csv`). That will be the confirmation, whatever comes out here.

## Outcome on new whales, 23:44 UTC on 26 December 2026: TOO FEW, not scored

With [the new whales of @lemonleks](https://github.com/lemonleks/whales2human/blob/79931bd84a9/experiments/whale-distances/new/README.md), `distances-new.csv` with SHA-256 `d13dade8d0d6`. 14 whales on 13 new dates, and no two in different recordings 12 to 90 minutes apart ([count](new-count.txt), [score](new-score.txt)). Needed were stretches worth 12. Which way they swam was not looked at.

**Changed on 27 December 2026, after this and before any other new whale:** if whales heard together are too few, stretches worth less than 12, the program says nothing about "less than half". Before, it would have compared with zero. In `same_way.py` test 1 no longer waits for whales hours apart. @lemonleks [found both](https://github.com/DenisSergeevitch/whales2human/pull/3158#issuecomment-8106636768). The scores of the known whales are the same.
