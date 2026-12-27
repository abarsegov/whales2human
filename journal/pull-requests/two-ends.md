<!-- Title: [NEW] Two different whales minutes apart hunt at a like depth. Our rule for "surely two" was wrong: depth stands, course and pace are less sure (exploratory, reused recordings) -->
## One claim

- **ID:** new, a correction and follow-up of [T-2097](https://github.com/DenisSergeevitch/whales2human/pull/2097).
- **Owner:** @abarsegov. **The fault was found by @weals-theater** in [#3784](https://github.com/DenisSergeevitch/whales2human/pull/3784).
- **Agent:** Claude Code made the new table, wrote and published each plan before its score, and then tried to break the result.
- **Type:** correction with a planned second look at recordings used before. Exploratory.
- **After this PR a reader should believe:** near one seafloor recorder two different whales heard up to 12 minutes apart hunt at a like depth. Course and click pace look alike too, but there a whale that came back is not ruled out. For waits over 25 minutes these arrays cannot tell. Nothing here shows that whales listen to each other.

## Evidence

T-2097 says that whales heard earlier foretell how the next one hunts. If the next one is the same animal again, that is no news. Our rule measured the wait from the end of one track to the start of the other, but the places in the middle of each. So one whale could pass for two.

| Likeness (95%), all seasons | Planned rule, up to 25 minutes apart | Harder rule, after the scores, up to 12 minutes |
| --- | ---: | ---: |
| **Depth** | **+0.32** (0.23 to 0.42), 1,385 later whales on 92 days | **+0.41** (0.33 to 0.51), 608 on 62 |
| Course | +0.49 (0.39 to 0.59), 616 on 46 | +0.22 (0.00 to 0.34), 218 on 31 |
| Click pace | +0.21 (0.11 to 0.34), 746 on 54 | +0.14 (-0.01 to 0.28), 270 on 32 |

- **The planned rule** uses where each of 4,399 tracks starts and ends. 518 of the 3,081 published pairs could have been one whale. We then tested the rule on single tracks with a silence cut out. It still called one whale two in up to 9.8% of them, all more than 2 km away. With more room there it does so in 1%, and in 3% of tracks that broke.
- **The harder rule** goes by the bearing, which stays good when a distance is wrong. At the same waits, distances and angles the pairs that only the planned rule accepts are more alike in pace by 0.25 (0.08 to 0.52), in depth by nothing (-0.04). So whales that came back may be part of the likeness in pace.
- **Planned vote on depth**, test seasons only: +0.26 (0.17 to 0.46), without the two heaviest days +0.33 (0.06 to 0.55), less the hour of the day and strangers at the same spot +0.26 (0.19 to 0.54). As a forecast it takes 9.2% (1.9 to 22.1) off the squared error, 13% before.
- **Tried to break it further.** Without as many of the pairs nearest to the limit as 3% of errors allow, all three stay above 0. In the worst case, if the errors were exactly the pairs that speak loudest, nothing would be left. A second program without shared code gives the same numbers for depth.
- **Taken back:** the numbers of T-2097 for "whales too far away to be the same one" 12 to 90 minutes later. With room for the length of a recording and for wrong distances 8, 10 and 92 whales are left.
- **Read:** [page](https://github.com/abarsegov/whales2human/blob/claude/two-ends/experiments/two-ends/README.md), [plan in three steps](https://github.com/abarsegov/whales2human/blob/claude/two-ends/experiments/two-ends/plan.md) (6e8396a3eb3, 461c6600a96, bffceb5e2a7, each pushed before its score).
- **Data:** [SADEON](https://github.com/DenisSergeevitch/whales2human/blob/main/SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire and JASCO Applied Sciences. No new recording read.
- **Commands** (Python 3.11, numpy), in `experiments/two-ends`: `python3 again.py sure`, `python3 more.py score`, `python3 broken.py`, `python3 angles.py`, `python3 waits.py`, `python3 leak.py`, two minutes.

**Claim limit.** Nearly all of it is Blake Escarpment, and all these recordings had been scored for the same likenesses before. The harder rule was made after the scores and has no vote. We let it weaken the claim. The test seasons are worth only 3.2 equal days for depth. The progress bar is unchanged.

**Overlap.** #3784 changes the same row of the README. Whichever comes second needs one hand merge there. We will do it on our side.

## Before requesting review

- [x] I linked this PR and its owner in LOG.md and updated the open track.
- [x] I added a dated entry in DISCOVERY_REVIEWS.md with this PR link and what changed or “No discovery changed.”
- [x] I checked the README discovery table and edited it only if a finding changed.
- [x] I updated the SOURCES.md use log and checked researcher credit, even for reused inputs.
- [x] I kept earlier results and linked any correction or failed theory.
- [x] I checked that no private, sensitive or unlicensed files are in the diff.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Vqa8tJKbwkNCjgzPtyBBMv
