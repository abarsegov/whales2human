<!-- Title: [NEW] Where whales hunt now foretells how deep another whale hunts up to 45 minutes later (planned test, 634 later whales, held) -->
Stands alone. It builds on #1257, which found that whales heard in the same minute hunt at similar depths.

## One claim

- **ID:** NEW. Parent: T-1257.
- **Owner:** @abarsegov.
- **Agent:** Claude Code froze the plan, showed beforehand that the numbers are enough, scored it once and tried to break it. No second person has checked it.
- **Type:** planned test. The question arose at Blake Escarpment, November 2018 to 2020. The test uses all other seasons, and no later whale of them had been compared with an earlier one.
- **After this PR a reader should believe:** the depth at which sperm whales hunt now says something about the depth at which another whale hunts up to 45 minutes later. The later whale is too far away to be one of the earlier ones.

The finding gets a README row of its own. The progress bar is unchanged, because this shows a shared situation and no listening.

## Evidence

- **Plan:** `experiments/depth-ahead/plan.md`, commit 46780b675. All three votes had to lie above 0 with 95%.

| Earlier and later whale | Correlation of depths, 95% | Later whales, days |
| --- | --- | --- |
| **All days, vote 1** | **+0.29 (0.23 to 0.42)** | 634 on 50 |
| **Without the two heaviest days, vote 2** | **+0.32 (0.17 to 0.46)** | 234 on 48 |
| **Less the usual course of the day and strangers at the spot, vote 3** | **+0.29 (0.22 to 0.43)** | 583 on 48 |
| First seasons | +0.30 (0.17 to 0.42) | 1,009 on 60 |
| Whales of other days | -0.02 | |

- **As a forecast:** 12% (7 to 18%) off the squared error of the later whale's depth, with the coefficient taken from the first seasons.
- **Would chance pass?** In 1% of draws without any likeness. With the likeness first seen the plan holds in 96%.
- **Tried to break it:** the same whale again (a limit of 5 m/s: +0.32, 0.24 to 0.46), a wrong range (45 degrees apart or more: +0.23, 0.17 to 0.45), the three heaviest days out (+0.33, 0.15 to 0.49), bent sound (both nearer than 2.5 km: +0.41, 0.28 to 0.57). A second program without shared code gives the same pairs and values.
- **Beside the whale's own past (exploratory):** at Blake Escarpment the depth of the others adds +0.15, +0.14 and +0.14 in three seasons, five minutes ahead, and takes 7% (3 to 12%) off the error that the whale's own depth and speed leave.
- **What speaks against listening:** whales of recordings 15 to 45 minutes away tell as much as those of the moment.
- **Weakest point:** nearly all of it is Blake Escarpment. Savannah Deep alone gives +0.16 (-0.18 to 0.55) on 39 later whales. Two days of September 2018 hold 2,687 of the 3,081 pairs, and vote 2 leaves them out.
- **What would refute it:** a new season with 200 later whales or more and a correlation whose bounds lie below +0.15.
- **Sources:** SADEON in SOURCES.md, nothing new read. Tracks went through the check of echoes in #2272.
- **Replay:** `experiments/README.md#the-depth-of-a-later-whale`, three minutes from the published tables. No manual step.

## Before requesting review

- [x] I linked this PR and its owner in LOG.md and updated the open track.
- [x] I added a dated entry in DISCOVERY_REVIEWS.md with this PR link.
- [x] I checked the README discovery table and edited it only if a finding changed.
- [x] I updated the SOURCES.md use log and checked researcher credit, even for reused inputs.
- [x] I kept earlier results and linked any correction or failed theory.
- [x] I checked that no private, sensitive or unlicensed files are in the diff.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Vqa8tJKbwkNCjgzPtyBBMv
