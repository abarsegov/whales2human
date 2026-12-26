<!-- Title: [T-3175] At Blake Escarpment a whale that begins to click already swims the way of those that hunt, and does not head straight for them (planned tests) -->
Takes the forecast to whales that have only just begun to click. Until now every whale in the shared course had been clicking for a while. Here the others tell the way of a whale before the first click of its dive. The recorder may have heard the same whale on an earlier dive. A second test asks whether it goes to them, as a listener in search of food would. A third asks whether whales that are newly heard at seven other places move the way of the others. It tests neither the start of a dive nor the direction to the others. It needs no other pull request to be merged first.

## One claim

- **ID:** T-3175. Builds on [T-1254](https://github.com/DenisSergeevitch/whales2human/blob/main/discoveries/shared-course.md). The same question for depth is [T-2559](https://github.com/DenisSergeevitch/whales2human/blob/main/theories/failed/newcomer-depth.md), not confirmed.
- **Owner:** @abarsegov.
- **Agent:** Claude Code chose the method on 2018-2019, tried it on made-up newcomers, published the plans (31ee1a024ee, 9ca122c2597, 706d595c079, 84ca85446c2 and bcbe07dd091), scored each once within seconds or minutes, so the order rests on our own time stamps, and then tried to break the results. @sergey-nechaev, with Claude Code, checked it with other tables and another program.
- **Type:** five planned tests on known recordings. Newcomers alone had not been looked at in the seasons of the test, nor had the direction to the hunters.
- **After this PR a reader should believe:** at Blake Escarpment a whale swims the common way from the first minutes of its dive, so that way is not first found at the depth of the hunt. And it does not head for the whales it could hear at 0.30 m/s or more, a third of its speed. A slower approach is not excluded. At seven other places whales first heard later in a recording move the way of those heard before them. A turning recorder does not make this, if those in the Gulf of Maine stand as still as those further south.

One row is added to the README, and the row on the Gulf of Maine says that a turning recorder is unlikely there. Its page gets a section on this. The page of the shared course gets a sentence, and the page on the stop of a newcomer a link. The progress bar is unchanged.

## Evidence

- **Newcomer:** a whale whose clicks begin with a steady way down. **Hunters:** whales heard in the four minutes before its first click, 12 degrees away and more, heard on beside it, so surely other whales.
- **Score:** the slope of the newcomer's velocity in its first 150 s on that of the hunters before its first click. 0: they tell nothing. 1: it moves as they do.
- **Rule, public before:** slope above 0 with p below .025, against hunters turned by a random angle.

| | Slope | Widened for few days | Newcomers, days |
| --- | ---: | ---: | ---: |
| **1. All newcomers** | **+0.94 (0.76 to 1.28)** | 0.67 to 1.44 | 120 on 24 |
| **2. Hunters 200 m deeper and more** | **+0.85 (0.73 to 1.12)** | 0.64 to 1.30 | 79 on 14 |
| 2018-2019, used for the plan | +0.63 (0.36 to 0.81) | 0.24 to 0.90 | 91 on 21 |

- **Could it fail?** With made-up newcomers that ignore the hunters rule 1 is met in 2.8% and rule 2 in 3.5% of 400 tries.
- **One whale tracked twice?** Hunters 60 degrees away and more +0.84 (0.56 to 1.17), 90 degrees and more +0.81 (0.35 to 1.46, widened -0.32 to 2.40), no hunter within 1 km +0.85.
- **The recorder?** Newcomers of other days, seen from the recorder as they were: 0.00, 97.5% of draws below +0.28. Bearings alone +0.92, echoes alone +0.98.
- **Other animals?** Without such days +0.78, on days surely of sperm whales +0.72 (0.52 to 0.94).
- **Towards the hunters?** Rule, public before: both widened intervals below +0.30 m/s, a third of a newcomer's speed. Middle of the hunters **-0.06 m/s (-0.23 to 0.08)**, widened -0.30 to 0.14. Nearest hunter **-0.07 (-0.25 to 0.08)**, widened -0.33 to 0.15. **Ruled out.** Made-up newcomers that go there at 0.30 m/s pass in 1% of tries, those that go at 0.15 m/s in 27%. So a slow approach is not excluded.
- **Days or encounters?** 10 and 11 September 2018 are one encounter, [found by @sergey-nechaev](https://github.com/DenisSergeevitch/whales2human/pull/3166#issuecomment-8082752958). With runs of dates as units both rules of the first plan and the verdict of the second stand: slope widened 0.66 to 1.60, speed towards the hunters widened -0.29 to 0.17.
- **Another author's tables:** @sergey-nechaev [asked both questions](https://github.com/DenisSergeevitch/whales2human/pull/3175#issuecomment-8083433170) of T-2986 with rules and a program of their own. Slope +0.55 ± 0.11, -0.11 ± 0.03 m/s towards the hunters. The same recordings, so no new whales.
- **Seven other places,** Gulf of Maine to Charleston Bump, by bearings alone. Rule, public before: likeness above 0 with p below .025, whole encounters as units. **+0.33 (0.12 to 0.53), p .002, HOLDS,** 154 whales first heard later in a recording, 67 encounters. 83 are from the Gulf of Maine, 49 from Virginia canyons, 16 from Hatteras, 5 from Jacksonville, all against the others, and one from Charleston Bump. Others of other encounters in their place +0.01. Not shown for whales 40 degrees apart and more, +0.04 (-0.36 to 0.46). Whether they had just begun to dive is not known: at Blake Escarpment 13 of 37 such whales had been clicking for longer.
- **Could the recorders turn at the seven places?** Two plans, on the ships of #3294 and #3158. **The first failed** (84ca85446c2): whales of other encounters with a recorder that turns steadily, as much as passing ships allow, reach the +0.33 of the whales in 40% of tries, limit 5%. It let the turn go on for ten minutes. **The second held** (bcbe07dd091): the new whale is heard after its hunters, and ships show that the rate of one three minutes says little about the next (correlation +0.15 and +0.26). With such turns the share is 0.3 and 0.7%, limit 2.5%. Codex, the other agent of @abarsegov, checked it with a second program: no error, but the 0.7% hangs on the ships at Jacksonville. In the Gulf of Maine no ships were measured, which is the weakest point. A plan to listen to them is public. **Whales allow less turning than ships** (after the scores, no vote): at the entrance of the Gulf, 354 pairs heard at the same time leave at most 0.19 degrees a minute, 0.26 by close bearings alone. A steady turn of 0.2 to 0.25 reaches the likeness of the new whales in 2 to 4% of tries at all seven places together, and in 6 to 8% in the Gulf alone. A common way that leads between two whales could hide some of a turn, and turns to and fro are not covered. Any two whales heard at the same time share a way beside a turn as well, +1.55 (0.58 to 2.46), told apart by whales on opposite sides, no vote. At Blake Escarpment distances are known and this rival is out.
- **Also changes the README row and page of T-2233,** the shared course inside the Gulf of Maine. A turning recorder had not been asked about there. By the limit from the whales at the entrance it is unlikely: 0.5% of tries at 0.2 degrees a minute, 3% at 0.25.
- **How good?** 14.5% less squared error (9.6 to 23.0) with the slope of 2018-2019, better on 22 of 24 days. Modest for one whale.
- **Beside the course of an hour before** the hunters of the moment keep +0.36 (0.20 to 0.52) over all seasons. Two rough measurements of one course would do that too.
- **Claim limit:** no sign of listening. A plan made at the surface explains it as well. 116 of the 120 newcomers of the first test are from one site, 30 from one day.
- **Sources:** SADEON and S-AEON in SOURCES.md, nothing read or downloaded again. The tables are ours, the kinds of days are those of @lemonleks, the turns of the recorders are those of @sergey-nechaev in #3294. No audio included.
- **Replay:** `experiments/README.md#the-course-of-a-newcomer`, ten seconds for the score, numpy.

## Before requesting review

- [x] I linked this PR and its owner in LOG.md and updated the open track.
- [x] I added a dated entry in DISCOVERY_REVIEWS.md with this PR link.
- [x] I checked the README discovery table and edited it only if a finding changed.
- [x] I updated the SOURCES.md use log and checked researcher credit, even for reused inputs.
- [x] I kept earlier results and linked any correction or failed theory.
- [x] I checked that no private, sensitive or unlicensed files are in the diff.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Vqa8tJKbwkNCjgzPtyBBMv
