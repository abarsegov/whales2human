# Inside the Gulf of Maine whales share a way that lasts beyond one whale, by two planned tests on known recordings

Sperm whales heard at the same time inside the Gulf of Maine [tend to swim the same way](gulf-course.md). Whales heard half an hour or an hour apart do so too. That page left open why: "either a situation lasts for hours, or the same whales are heard again. This test cannot tell the two apart."

**Now it can be told, and it is both.** A whale heard again mostly keeps its way, +0.56 (0.40 to 0.73), where 1 means always the same way and 0 no relation. **But another whale, heard 12 to 90 minutes before or after, tends to go that way as well: +0.23 (0.05 to 0.40)** if we take only whales too far apart to be one, and **+0.24 (0.02 to 0.44)** if we tell two whales by the pulses in their clicks. A likeness of +0.23 is about 6 pairs of 10 on one way and 4 on opposite ways, by weight.

So whales there share something that outlasts a single whale's stay near the recorder. **What it is we do not know, and it is no sign that they listen.** Food, water that flows one way for an hour or two, and a way that a group keeps all fit.

[NEW] · owner @abarsegov, with a Claude Code agent. [First plan](../experiments/gulf-other-whales/plan.md) public as `d30eedd85f4`, [second plan](../experiments/gulf-other-whales/plan-pulses.md) as `11830e0e661`, each scored once a few seconds later, so the order rests on our own time stamps. **The recordings are not new.** That whales of different recordings are alike there, +0.27 within an hour, had been seen before. Not seen was the split into one whale and two. New whales will be the confirmation.

![How alike the ways of two whales are, with 95% intervals. One whale and itself later +0.56, two whales heard together +0.32, two whales 12 to 90 minutes apart +0.23 by place, +0.24 by pulses, +0.23 by either.](../experiments/gulf-other-whales/gulf-other-whales.png)

## Two ways to be sure that it is another whale

| Pairs in two recordings, 12 to 90 minutes apart | Likeness | Whales of other days as high | Pairs, dates |
| --- | ---: | ---: | ---: |
| **1. Too far apart to be one whale** | **+0.23 (0.05 to 0.40)** | 0 of 2,000 | 925 on 67 |
| **2. Two whales by their pulses** | **+0.24 (0.02 to 0.44)** | 0 of 2,000 | 634 on 47 |
| Two by either mark, one by neither, no test of its own | +0.23 (0.08 to 0.38) | 0 of 2,000 | 1,389 on 75 |
| For comparison: one whale by its pulses | +0.56 (0.40 to 0.73) | | 305 on 45 |
| For comparison: heard together, so two | +0.32 (0.11 to 0.51) | | 318 on 58 |

Both rules held ([first](../experiments/gulf-other-whales/score.txt), [second](../experiments/gulf-other-whales/marks-score.txt)): the lower end above 0, and strangers as alike in at most 2.5% of tries. The two are not independent, 161 pairs are in both.

1. **By place.** @lemonleks worked out [how far these whales are](https://github.com/lemonleks/whales2human/tree/788f900dd6b/experiments/whale-distances) from the echoes of their clicks, each with a least and a greatest distance. We take a pair only if no distances within these limits let one whale swim from the first place to the second at 2 m/s.
2. **By pulses.** A click is a series of pulses, and their spacing [grows with the body and stays with the whale](own-pace.md#knowing-a-whale-again). More than 0.3 ms apart are two whales. That rule was fixed in December for another question and uses no distance. Only 980 of 2,186 whales have a clear spacing, mostly large males.

The whales are those of three recorders 85 km inside the entrance and two in Jordan Basin, 2022 to 2025. The interval comes from stretches of up to seven dates drawn again, widened for few and unequal ones.

## Tried to break it

After the first score, without a vote ([program](../experiments/gulf-other-whales/attacks.py), [output](../experiments/gulf-other-whales/attacks.txt), [both marks](../experiments/gulf-other-whales/together.txt)).

- **One whale taken for two by a wrong distance.** This worried us most. Where another whale of the second recording could be the first one, only +0.12 (-0.14 to 0.34) was left, and +0.36 where none could. That is what wrong distances would look like. **So we made the second plan.** The pulses say that it is not so: of the pairs that are two by place 5% have one spacing (9 of 170). Whales heard together, surely two, have it in 6% (5 of 81). In the suspicious part it is 11% (6 of 56). To make all of the result about half of the pairs would have to be one whale
- **One whale read as two by its pulses.** Of whales alone in their recording, on one bearing and less than half an hour apart, 2 of 40 read as two. Again about half would be needed
- **A recorder that turns** moves all bearings the same way round. [We could not rule it out](gulf-course.md#could-the-recorders-turn) for whales heard together. A turn makes whales on one side alike and whales on opposite sides unlike, by as much, so the two parts add up to 0. They add up to **+0.43 (0.07 to 0.77)**, with whales heard together +0.47 (0.11 to 0.81). So a turn alone does not fit. **Made-up turns say the same** ([output](../experiments/gulf-other-whales/turns.txt)): whales of other days heard by a recorder that turns during each visit, by six amounts, give 0.00 to +0.02 on average, and none of 1,200 tries comes as high as the real pairs. This was thought of after the scores
- **The tide** of an ocean model taken off, in full or by half: +0.23 (0.07 to 0.38)
- **One stretch of dates.** Without the heaviest +0.23 (0.06 to 0.39), without any one +0.21 to +0.28. For the second test alone +0.23 (-0.02 to 0.46), so it is not strong by itself

## What is weak

- **Mostly less than an hour.** Of the pairs too far apart to be one half are up to 22 minutes apart, nine in ten up to 57. By either mark +0.27 (0.09 to 0.44) at 12 to 30 minutes, +0.19 (-0.03 to 0.39) at 30 to 60, +0.21 (0.00 to 0.47) at 60 to 90. After three hours [nothing is left](../experiments/gulf-course-new-dates/known.txt), one whale or two
- **Jordan Basin alone does not show it,** +0.19 (-0.07 to 0.41). 85 km inside does, +0.29 (0.14 to 0.46)
- **Ships confirm the distances up to 4.6 km only.** Pairs with both whales within that give +0.40 (-0.05 to 0.75), 118 pairs. The second test needs no distance
- **How much one whale keeps its way more than two whales do** was not planned: +0.34 more (0.12 to 0.57)
- **Water** that flows one way for an hour or two stays possible. One that lasts for hours does not fit whales already known. A [test of that](../experiments/gulf-course-new-dates/plan.md) is frozen and waits for new whales

At Blake Escarpment, some 1,800 km to the south and with whales placed in depth, whales too far apart to be one [share a course an hour later too](shared-hour.md).

## What would settle it

Whales of dates nobody has looked at, through the same program with nothing changed: `other_whales.py score NEW OLD known-dates.csv`. If they fail the rule, this page will say so.

[Commands](../experiments/README.md#other-whales-later-inside-the-gulf) · [All readings of the first test](../experiments/gulf-other-whales/after.txt)
