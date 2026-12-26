# Plan: where will another whale hunt an hour from now?

**Outcome, added after the score: NOT SHOWN, see the [result](README.md).** Everything below is as it was before.

Written on 26 December 2026, 22:42 UTC, before the place of any later whale was set beside an earlier one in a season other than 2018-2019. Owner @abarsegov, with a Claude Code agent.

**Why.** Whales that hunt at one place within an hour or two of each other are alike in course, depth and click pace ([T-2097](../../discoveries/shared-hour.md)). Nobody knows what they share. Two answers foretell different things. **If it is a patch of food that stays, the next whales hunt where the earlier ones hunted. If the company goes on, or the food or the water that carries it, they hunt further along the way of the earlier ones.** We found no page that asks where another whale will be.

**Question.** Take one hunting whale: its place and its velocity, both from its clicks. Do they foretell where **another** whale hunts 0.3 to 1.5 hours later?

**How we know that it is another whale.** The whale heard later may be the first one again, and it surely lies on its own way. But two whales heard at the same time cannot both be it. So of the whales heard together in the later recording we leave out the one that is **closest to where the first whale would have got to**. The others were heard beside that one, for 120 s or more and 12 degrees away or more. This choice works against us: it takes away the whale that fits best. Velocities of other days give -0.15 and not 0.

## Measure

[`next_place.py`](next_place.py), from the [table of places and velocities](../whole-velocity/plan.md) of #3166. The recorder is the middle.

place of the later whale = **stays** × place of the earlier whale + **goes on** × (velocity of the earlier whale × hours between them)

Least squares, both directions of the compass alike, no constant. Each pair of recordings counts once, shared by its pairs of whales. A patch that stays gives *stays* near 1 and *goes on* 0. The vote is on **goes on**.

- **Recordings:** the second starts 0.3 to 1.5 hours after the first, same recorder. Hours between two whales: from the middle of one track to the middle of the other.
- **Velocity:** the most likely one behind all windows of the whale, pulled towards 0 for its errors, `velocity()` of #3166 with its constants (0.40 and 0.25 m²/s² for each axis).
- **Interval:** whole stretches of dates drawn, 4,000 times. A stretch is dates of one place at most two apart. Then widened for few and unequal stretches by the rule of [#2716](https://github.com/DenisSergeevitch/whales2human/pull/2716), as in #3166.

## Recordings

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), four-channel landers.

| | Pairs of recordings | Stretches of dates | Worth as many equal ones | Heaviest |
| --- | ---: | ---: | ---: | ---: |
| 2018-2019, Blake Escarpment, for choosing | 510 | 14 | 4.2 | 42% |
| **Test: Blake Escarpment 2017-2018 and 2019-2020, Savannah Deep, Wilmington** ([count](count.txt)) | **664** | **27** | **6.9** | 29% |
| without days on which other animals may have clicked ([rule](../which-animal/README.md#which-days)) | 643 | 24 | 6.7 | 29% |

No date is in both. **These recordings are spent for other questions.** In the test seasons we have seen course, depth, pace and velocity, and that courses 0.2 to 1.5 hours apart are alike, +0.30. So a yes is what we expect, and a yes is no independent sign that whales share a course. The place of a later whale beside an earlier one has not been looked at there.

**Seen in 2018-2019, freely** ([every look](explore.txt), and an unplanned one of 26 December, 01:45 UTC, in our [journal](https://github.com/abarsegov/whales2human/blob/claude/awesome-bardeen-nn9g78/journal/JOURNAL.md), E158): goes on +0.26 (0.08 to 0.38, widened -0.05 to 0.47), stays +0.41. It fades after 1.5 hours and is gone after 3. First we told whales apart by the pulses in their clicks, +0.30 (0.09 to 0.54). In 2019-2020 those pairs come from 3.2 stretches, too few, and in 2017-2018 pulses cannot be read. So we took the rule above.

## Rule, scored once

- **HOLDS:** the widened interval of *goes on* lies above 0, with all days and without the days of other animals.
- **LEANS ON DAYS OF OTHER ANIMALS:** only with all days.
- **NOT SHOWN:** otherwise. That would not say that whales stay.

We foretell HOLDS, with a value between +0.15 and +0.35.

**Could it come out by itself, and could we see it?** Earlier whales, hours and who was heard with whom as in the test, later whales made up, 200 worlds each ([output](worlds.txt)):

| Later whales | Goes on | HOLDS in |
| --- | ---: | ---: |
| Only the first whale itself goes on, straight or wandering, the others hunt near the old place | -0.05 to -0.03 | 0% |
| Each goes on, but every one its own way | -0.06 | 0% |
| Nobody goes on | -0.08 | 0% |
| The company goes on a quarter of the way | 0.00 | 0% |
| Half of the way | +0.07 | 16% |
| **In full** | **+0.22** | **100%** |
| In full on average, but unlike from stretch to stretch | +0.20 | 51% |

So +0.22 already means that the whole company goes on, and the test sees nothing weaker than half of that.

**No vote, printed after the score:** each season, without the one and the two heaviest stretches, turned round at random, velocities of other days, any later whale, other hours, and the error of the forecast place in km with both numbers taken from 2018-2019.

## What it cannot say, whatever comes out

- **That whales follow or hear each other.** Whales that each keep their own course for an hour, and had the same course to begin with, give the same.
- **What moves.** Food that drifts, water that carries all, or whales that travel together. Only a patch that stays in its place is at stake.
- Whales are heard within some 4 km only. Those that went further are missing, which makes both numbers smaller.
