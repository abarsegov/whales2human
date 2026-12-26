<!-- Title: [T-3173] Neither water alone nor one fixed line of the sea floor gives hunting whales their common course, in the models tried (two planned tests) -->
Takes away two rivals of the shared course by the movements of the whales themselves: a current, and a line of the sea floor that they follow this way or that. It needs no other pull request to be merged first.

## One claim

- **ID:** T-3173. About [T-1254](https://github.com/DenisSergeevitch/whales2human/blob/main/discoveries/shared-course.md) and [T-1522](https://github.com/DenisSergeevitch/whales2human/blob/main/discoveries/group-keeps-course.md).
- **Owner:** @abarsegov.
- **Agent:** Claude Code chose the method on 2018-2019, tried it on made-up whales, published the plans (1ec214117de and 9607e5ecd55), scored each once within seconds or minutes, so the order rests on our own time stamps, and then tried to break the results. @sergey-nechaev, with Claude Code, checked both scores, the first with a second program.
- **Type:** two planned tests on known recordings. Neither the speed on the common way nor a common line had been looked at in the seasons of the test.
- **After this PR a reader should believe:** of the currents and lines we modelled, neither a current alone nor one fixed line of the place for most groups makes hunting whales swim the same way. A weak current may add a little. A loose line stays possible, and so does a line that up to half of the groups follow (51% in the test, 37% over all seasons, would give the upper end of the widened interval).

One row is added to the README, and two pages that name the current as a rival get a link. The progress bar is unchanged.

## Evidence

- **The idea:** whoever swims with a current is fast over the ground, whoever swims against it is slow. A common direction that whales only choose makes nobody fast.
- **The score:** the likeness of two whales' velocities is split into "same way" and "faster on that way". The score is the share of the second part.
- **Rule, public before:** water alone is ruled out if the interval, widened for few and unequal days, ends below what made-up whales give that are carried by water.

| | Share by speed | Widened | Tracks, days |
| --- | ---: | ---: | ---: |
| **Planned test** | **+0.09 (0.00 to 0.15)** | **-0.03 to 0.16** | 216 on 44 |
| Made-up whales, carried by water | +0.23 | | |
| Made-up whales, a direction is chosen | +0.03 | | |
| Without days marked as other animals, after the score | +0.09 (-0.03 to 0.15) | -0.08 to 0.17 | 180 on 38 |
| All three seasons, a summary and no test | +0.10 (0.04 to 0.15) | 0.02 to 0.16 | 450 on 66 |

A track is one whale in one recording. The same whale can be in several.

- **Could it fail?** 200 worlds each: with water alone, in five variants, the rule is wrong in 0 to 4%. With a chosen direction it is met in 98%.
- **Real whales on a made-up current:** each turned by an angle of its own, which destroys the common course and keeps real speeds and errors. The score finds the current, +0.22, and none of 400 is as low as the real one.
- **A line of the sea floor:** whales that go along a slope, this way or that, would share its line with whales of other days. Rule: below half of what made-up whales on a line give. Whales 3 days apart or more share **+0.01 (-0.05 to 0.08)**, widened to 0.09, 227 tracks on 49 days. A line gives +0.36. Whales within 1.5 hours share +0.24. Real groups turned onto a line give +0.35, so the score sees one. A loose line, from which groups stray by 30 degrees, stays possible.
- **Whole encounters:** 10 and 11 September 2018 are one encounter cut by midnight. With runs of dates as units both verdicts stay, widened to 0.17 (limit 0.23) and to 0.13 (limit 0.18).
- **Days of other animals:** asked for in the [review by @DenisSergeevitch](https://github.com/DenisSergeevitch/whales2human/pull/3173#pullrequestreview-6514796848). Without the seven recorder-days that @lemonleks marks `other` both decisions stay. The widened intervals end at 0.17 and 0.14 by days, and at 0.18 (limit 0.23) and 0.169 (limit 0.18) by runs of dates. The second is close to its limit.
- **How much water is possible?** Half or more is unlikely (2.8% of worlds in the test, 0.2% over all seasons). A tenth fits well.
- **Open:** something small adds speed. The few whales that go against the others are slow. A weak current, whales that stay to feed, or whales a little faster in company would all do that.
- **Claim limit:** the currents and straight lines that we made up are ruled out, not every water and every sea floor. No sign of listening. Food that moves can give whales one direction too. Whales that *choose* to go with a current may be carried more. 192 of the 216 tracks are from Blake Escarpment.
- **Sources:** SADEON and SHYCOM in SOURCES.md, nothing read or downloaded again. The table of windows is ours. No audio included.
- **Replay:** `experiments/README.md#swim-or-drift`, ten seconds for the score, numpy.

## Before requesting review

- [x] I linked this PR and its owner in LOG.md and updated the open track.
- [x] I added a dated entry in DISCOVERY_REVIEWS.md with this PR link.
- [x] I checked the README discovery table and edited it only if a finding changed.
- [x] I updated the SOURCES.md use log and checked researcher credit, even for reused inputs.
- [x] I kept earlier results and linked any correction or failed theory.
- [x] I checked that no private, sensitive or unlicensed files are in the diff.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Vqa8tJKbwkNCjgzPtyBBMv
