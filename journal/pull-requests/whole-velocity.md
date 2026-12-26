<!-- Title: [T-3166] Do neighbours foretell how fast a hunting whale comes nearer or goes away? Not shown (planned test not met) -->
A planned test with a new kind of measurement for a known link. It does not meet its rule. It needs no other pull request to be merged first.

**Changed after the [review by @DenisSergeevitch](https://github.com/DenisSergeevitch/whales2human/pull/3166#pullrequestreview-6514745428).** This pull request first said that the test holds. The program broke our own plan in two places. Corrected and scored again, the test is not met. The finding is withdrawn, the README row is gone, and the page is now an open question.

## One claim

- **ID:** T-3166. Builds on [T-1522](https://github.com/DenisSergeevitch/whales2human/blob/main/discoveries/group-keeps-course.md) and [T-1254](https://github.com/DenisSergeevitch/whales2human/blob/main/discoveries/shared-course.md).
- **Owner:** @abarsegov.
- **Agent:** Claude Code chose the method on 2018-2019, tried it on made-up whales, published the plan (848bc66e198), scored minutes later, and then tried to break the result. After the review it corrected program, table and plan note in public (ba2e5c31b0e) and scored again. @sergey-nechaev, with Claude Code, checked the first score.
- **Type:** planned test on known recordings, second score after a correction.
- **After this PR a reader should believe:** it is not shown that the neighbours of a hunting whale foretell whether it comes nearer to the recorder or goes away in the next two minutes, beyond its own past and beyond the whales heard there before. A slope as large as foretold is there, but one encounter carries half of it.

No finding is added to the README. The progress bar is unchanged.

## Evidence

- **What is new:** everything we knew of movement came from the change of bearing, the speed across the line of sight. The speed away from the recorder comes from the delay of the surface echo. It had not been scored.
- **Comparison:** the base holds the whale's own last four minutes and whole recording, all whales heard there up to 1.5 hours before, the usual velocity of the place, and a fault that moves all whales alike as seen from the recorder. The slope says how much of what the neighbours add comes true, 0 to 1.
- **Rule, public before:** the interval, widened for few and unequal days, stays above 0, also without days on which other animals may have clicked.

| Speed away from the recorder, next two minutes | Slope | Widened | Cases, days |
| --- | ---: | ---: | ---: |
| **Planned test** | **+0.73 (0.24 to 0.93)** | **-0.03 to 1.05** | 989 on 33 |
| **Without days of other animals** | **+0.72 (0.22 to 0.94)** | **-0.02 to 1.04** | 975 on 29 |
| Runs of dates as units | +0.73 (0.21 to 0.94) | -0.19 to 1.10 | 989 in 23 |
| Without 10 and 11 September 2018 | +0.39 (0.15 to 0.57) | -0.02 to 0.70 | in 22 |
| First score, broke the plan | +0.79 (0.30 to 1.01) | 0.01 to 1.15 | 1,121 on 43 |

- **What was wrong:** the plan asks for neighbours 12 degrees apart and heard together for 120 seconds, the program took 5 degrees and 20 seconds. And the forecast was seen along the bearing of the two minutes that it foretells, which nobody knows yet. All outputs of the first score are kept and can be made again.
- **Whole encounters:** @sergey-nechaev [found](https://github.com/DenisSergeevitch/whales2human/pull/3166#issuecomment-8082752958) that days are the wrong units. 10 and 11 September 2018 are one encounter and carry 53% of the weight.
- **All seasons together,** a summary and no test, stay above 0 with runs of dates: +0.68, widened 0.20 to 0.96, and +0.50 (0.20 to 0.72) without the largest one.
- **Whales of other days** in the place of the neighbours give +0.28 and not 0. Neighbours less such strangers +0.45 (-0.02 to 0.68).
- **Could the recorder turn?** @SeiOkami asked it in [#3195](https://github.com/DenisSergeevitch/whales2human/pull/3195). Turning changes no distance. The speeds away from the recorder alone give a common velocity at Blake Escarpment, +0.37 (0.20 to 0.51) m²/s², widened 0.11 to 0.59, 39 encounters, and no turning beside it. Looked at after the scores. 2019-2020 alone leaves it open.
- **Claim limit:** no sign of listening. Whales that ignore each other but share a velocity for an hour give the same. Water that carries them all stays open: two ocean models disagree about the current of single days. 963 of the 989 cases come from Blake Escarpment.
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
