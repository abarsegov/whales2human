<!-- Title: [T-3834] Two different whales minutes apart hunt at a like depth. A like course is open, a like click pace is not shown (exploratory, reused recordings) -->
## One claim

- **ID:** T-3834, a correction and follow-up of [T-2097](https://github.com/DenisSergeevitch/whales2human/pull/2097).
- **Owner:** @abarsegov. **The fault was found by @weals-theater** in [#3784](https://github.com/DenisSergeevitch/whales2human/pull/3784).
- **Agent:** Claude Code made the new table, wrote and published each plan before its score, and then tried to break the result.
- **Type:** correction with a planned second look at recordings used before. Exploratory.
- **After this PR a reader should believe:** near one seafloor recorder two different whales heard up to 45 minutes apart hunt at a like depth. Whether they swim a like course is open, a like click pace is not shown. Nothing here shows that whales listen to each other.

## Evidence

T-2097 says that whales heard earlier foretell how the next one hunts. If the next one is the same animal again, that is no news. Our rule measured the wait from the end of one track to the start of the other, but the places in the middle of each. So one whale could pass for two. We judged again in two ways, by better distances and by body size.

**1. By body size, which needs no distance.** The gap between the pulses inside a click grows with the whale. Whales more than 0.3 ms apart, 1 to 45 minutes from one to the next. Two plans, each public before its score:

| Different size | Likeness (95%) | Later whales, dates | Verdict |
| --- | ---: | ---: | --- |
| **Depth** | **+0.40** (0.28 to 0.51) | 754 on 50 | passes |
| **Course** | **+0.32** (0.20 to 0.45) | 457 on 41 | passes, but see below |
| Click pace | +0.09 (-0.04 to 0.20) | 736 on 54 | not shown |

- **Tried on single whales first:** two halves of one track differ by more than 0.3 ms in 11%. So the plan asked depth and course to keep the whole interval above 0.07, the share of such whales among the pairs.
- **Tried to break it:** with sizes more than 1.2 ms apart +0.35 (0.13 to 0.56) and +0.51 (0.32 to 0.70). With size and distance both saying "two" +0.30 (0.12 to 0.47) and +0.46 (0.12 to 0.75). Whales most likely the same one give +0.46 and +0.32, hardly more. Whales of other days at the same hour give up to +0.12 in depth.
- **The hardest check, after the scores:** one whale that swims on is heard next ahead of its last place. So only later whales behind it: depth +0.39 (0.29 to 0.47), dates turned round never as high. **Course +0.26 (0.00 to 0.44), as high in 4.4%.**
- **Without the loudest pairs** (asked for in review): as many pairs as we expect to be one whale, taken from those that bring most. Depth keeps +0.20 (0.09 to 0.30), **course nothing, -0.01 (-0.18 to 0.17), so the course is open.** This is one try and no worst case. With one date kept whole, found by @DenisSergeevitch, the interval for the depth begins at 0.05, below the 0.07 of the plan.
- **As a forecast** (no vote) the earlier whales take 20% (8 to 33%) off the squared error for depth, 8% (0 to 18%) for course.
- **How long:** the depth to 1.5 hours.

**2. By distance.**

| Likeness (95%), all seasons | Planned rule, up to 25 minutes apart | Harder rule, after the scores, up to 12 minutes |
| --- | ---: | ---: |
| **Depth** | **+0.32** (0.23 to 0.42), 1,385 later whales on 92 days | **+0.41** (0.33 to 0.51), 608 on 62 |
| Course | +0.49 (0.39 to 0.59), 616 on 46 | +0.22 (0.00 to 0.34), 218 on 31 |
| Click pace | +0.21 (0.11 to 0.34), 746 on 54 | +0.14 (-0.01 to 0.28), 270 on 32 |

- **The planned rule** uses where each of 4,399 tracks starts and ends. 518 of the 3,081 published pairs could have been one whale. We then tested the rule on single tracks with a silence cut out. It still called one whale two in up to 9.8% of them, all more than 2 km away. With more room there it does so in 1%, and in 3% of tracks that broke.
- **The harder rule** goes by the bearing, which stays good when a distance is wrong. At the same waits, distances and angles the pairs that only the planned rule accepts are more alike in pace by 0.25 (0.08 to 0.52), in depth by nothing (-0.04). So whales that came back may be part of the likeness in pace.
- **Planned vote on depth**, test seasons only: +0.26 (0.17 to 0.46), without the two heaviest days +0.33 (0.06 to 0.55), less the hour of the day and strangers at the same spot +0.26 (0.19 to 0.54). As a forecast it takes 9.2% (1.9 to 22.1) off the squared error, 13% before.
- **Tried to break it further.** Without as many of the pairs nearest to the limit as 3% of errors allow, all three stay above 0. If the errors were exactly the pairs that speak loudest, 1% of errors would leave only the course, +0.18 (0.03 to 0.32), and 3% nothing. A second program without shared code gives the same numbers for depth.
- **Taken back:** the numbers of T-2097 for "whales too far away to be the same one" 12 to 90 minutes later. With room for the length of a recording and for wrong distances 8, 10 and 92 whales are left.
- **Read:** [page](https://github.com/abarsegov/whales2human/blob/claude/two-ends/experiments/two-ends/README.md), [plan in three steps](https://github.com/abarsegov/whales2human/blob/claude/two-ends/experiments/two-ends/plan.md) (6e8396a3eb3, 461c6600a96, bffceb5e2a7, each pushed before its score). [Page on body size](https://github.com/abarsegov/whales2human/blob/claude/two-ends/experiments/two-sizes/README.md), [plan in two steps](https://github.com/abarsegov/whales2human/blob/claude/two-ends/experiments/two-sizes/plan.md) (1cbdb4a4d76, b21c316c76c).
- **Data:** [SADEON](https://github.com/DenisSergeevitch/whales2human/blob/main/SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire and JASCO Applied Sciences. 1,137 recordings of 2018 to 2020 read again for the body sizes.
- **Commands** (Python 3.11, numpy), in `experiments/two-ends`: `python3 again.py sure`, `python3 more.py score`, `python3 broken.py`, `python3 angles.py`, `python3 waits.py`, `python3 leak.py`, two minutes. In `experiments/two-sizes`: `python3 sizes.py score`, `python3 sizes.py score depth ranged.csv`, `python3 sizes.py score sideways ranged.csv`, `python3 breaks.py`, `python3 behind.py`, `python3 errors.py`, two minutes.

**Claim limit.** Nearly all of it is Blake Escarpment, and all these recordings had been scored for the same likenesses before. The harder rule by distance was made after the scores and has no vote. A size is clear in 40% of the whales. For whales of one size more than 60 degrees apart no likeness is seen in depth or course (174 and 110 whales). The progress bar is unchanged.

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
