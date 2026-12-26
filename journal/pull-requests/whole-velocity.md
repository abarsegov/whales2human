<!-- Title: [T-3166] Neighbours foretell how fast a hunting whale comes nearer or goes away (planned test: held by days, not by whole encounters) -->
A new kind of measurement for a known link. It needs no other pull request to be merged first.

## One claim

- **ID:** T-3166. Builds on [T-1522](https://github.com/DenisSergeevitch/whales2human/blob/main/discoveries/group-keeps-course.md) and [T-1254](https://github.com/DenisSergeevitch/whales2human/blob/main/discoveries/shared-course.md).
- **Owner:** @abarsegov.
- **Agent:** Claude Code chose the method on 2018-2019, tried it on made-up whales, published the plan (848bc66e198), scored once minutes later, so the order rests on our own time stamps, and then tried to break the result. @sergey-nechaev, with Claude Code, checked the score.
- **Type:** planned test on known recordings. In the seasons of the test this speed had never been set beside another whale's.
- **After this PR a reader should believe:** where the neighbours of a hunting whale go now probably foretells a little of whether it comes nearer to the recorder or goes away in the next two minutes, beyond its own past and beyond the whales heard there before. The planned test alone does not settle it.

One row is added to the README. The progress bar is unchanged.

## Evidence

- **What is new:** everything we knew of movement came from the change of bearing, the speed across the line of sight. The speed away from the recorder comes from the delay of the surface echo. It had not been scored.
- **Comparison:** the base holds the whale's own last four minutes and whole recording, all whales heard there up to 1.5 hours before, the usual velocity of the place, and a fault that moves all whales alike as seen from the recorder. The slope says how much of what the neighbours add comes true, 0 to 1.
- **Rule, public before:** the interval, widened for few and unequal days, stays above 0, also without days on which other animals may have clicked.

| Speed away from the recorder, next two minutes | Slope | Widened | Cases, days |
| --- | ---: | ---: | ---: |
| **Planned test** | **+0.79 (0.30 to 1.01)** | **0.01 to 1.15** | 1,121 on 43 |
| **Without days of other animals** | **+0.77 (0.27 to 1.00)** | **0.01 to 1.12** | 1,092 on 37 |
| 2017-2018 alone | +1.00 (0.48 to 1.18) | 0.03 to 1.34 | 537 on 18 |
| 2019-2020 alone | +0.31 (-0.14 to 0.81) | -0.47 to 1.18 | 547 on 18 |

- **Could it fail?** Made-up whales, 200 worlds each: it passes in 0.5% if nothing is shared, in 1% with a fault of the instrument, in 96% with as much in common as in 2018-2019.
- **It holds by days, as planned, and not by whole encounters.** @sergey-nechaev [found](https://github.com/DenisSergeevitch/whales2human/pull/3166#issuecomment-8082752958) that 9 to 11 September 2018 are one encounter cut by midnight UTC. It carries 51% of the weight. With runs of dates as units the widened interval is -0.23 to 1.21. So the planned test alone does not show it.
- **All seasons together,** a summary and no test, stay above 0 with whole encounters: +0.72, widened 0.15 to 1.04, and +0.54 (0.16 to 0.78) without the largest one.
- **Not foretold:** whales of other days in the place of the neighbours give +0.20 and not 0. Neighbours less such strangers +0.58 (0.14 to 0.81). The usual velocity of the season does not explain the neighbours.
- **Could the recorder turn?** @SeiOkami asked it in [#3195](https://github.com/DenisSergeevitch/whales2human/pull/3195). Turning changes no distance. The speeds away from the recorder alone give a common velocity at Blake Escarpment, +0.35 (0.20 to 0.49) m²/s², widened 0.12 to 0.56, 40 encounters, and no turning beside it. Looked at after all scores. 2019-2020 alone leaves it open.
- **Small as a forecast:** 3.9% (1.2 to 6.2) less squared error.
- **Claim limit:** no sign of listening. Whales that ignore each other but share a velocity for an hour give the same. Water that carries them all stays open: two ocean models disagree about the current of single days. 1,084 of the 1,121 cases come from Blake Escarpment.
- **Sources:** SADEON in SOURCES.md, no recording read again. The table of windows is ours. No audio included.
- **Replay:** `experiments/README.md#whole-velocity`, two minutes, numpy. Tracks come from `adeon/scan.py`.

## Before requesting review

- [x] I linked this PR and its owner in LOG.md and updated the open track.
- [x] I added a dated entry in DISCOVERY_REVIEWS.md with this PR link.
- [x] I checked the README discovery table and edited it only if a finding changed.
- [x] I updated the SOURCES.md use log and checked researcher credit, even for reused inputs.
- [x] I kept earlier results and linked any correction or failed theory.
- [x] I checked that no private, sensitive or unlicensed files are in the diff.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Vqa8tJKbwkNCjgzPtyBBMv
