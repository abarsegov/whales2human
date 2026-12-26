<!-- Title: [T-3007] The shared course is not mainly a habit of the place, the hour or the tide at Blake Escarpment (planned test held). Undecided at 24 other recorders -->
An answer to a part of the question @solucas1 left open in [#2725](https://github.com/DenisSergeevitch/whales2human/pull/2725). Three planned tests: one at 24 recorders, undecided, and since 26 December one at Blake Escarpment, which decides it there for a habit that is the same every year, and one at four other places. It needs no other pull request to be merged first.

## One claim

- **ID:** T-3007. Adds to T-1254, T-1977, T-2233 and T-2725.
- **Owner:** @abarsegov.
- **Agent:** Claude Code wrote the plans, tried the rules on made-up whales, scored each once, the first within minutes and the other two within seconds of the plan, so the order rests on our own time stamps, and then tried to break the results.
- **Type:** three tests of rival explanations on known whales, plans public before the scores (1cc728f2475, 393687f95e0 and 427a5c14943). No new recordings. Whales of different years had not been compared.
- **After this PR a reader should believe:** at Blake Escarpment a habit of the place at that hour, or a tide, is not the main cause of the shared course. The common way lasts for some hours, and then the whales have another one. At 24 recorders inside the Gulf of Maine and off Virginia to Florida, strangers at the same hour show no likeness in course if they are 3 to 15 days apart (up to +0.12 is not excluded). Those 15 to 60 days apart are a little alike inside the Gulf, which speaks for a habit there. Whether two whales of one recording are more alike than such strangers stays **undecided**, by a hair.

One sentence is added to the README row of the shared course. The progress bar is unchanged.

## Evidence

**Blake Escarpment, three years on one compass.** The recorders have no compass. @lemonleks found their north from passing ships ([#3158](https://github.com/DenisSergeevitch/whales2human/pull/3158)), so whales of different years can be compared. **#3158 is still open.** @sergey-nechaev fitted the north again with a second program, and all 21 recorders agree within 0.9 degrees.

| Mean product of two velocities, m²/s² per axis | Value | Widened 95% |
| --- | ---: | ---: |
| Two whales of one recording, 44 encounters | +0.232 | 0.144 to 0.316 |
| **Planned: whales of another year within an hour of the same time of day**, 77 encounters | **+0.004** | **-0.026 to 0.037** |
| Difference | +0.228 | 0.141 to 0.312 |
| No vote: same phase of the daily tide, another year | -0.001 | -0.038 to 0.032 |
| No vote: same phase of the main tide, another year | -0.003 | -0.024 to 0.018 |

- **Could it fail?** A habit that makes half of the common way is found in 98% of 200 made worlds, one that makes a quarter in 60%. Without a habit the verdict "habit" never came.
- **The measure sees a common way where there is one:** recordings of one stay up to half an hour apart +0.21, 1.5 to 4 hours +0.05, later nothing.
- **Not a wrong north:** with the norths that suit a habit best the value is +0.02.
- **Not our tracks:** the tables of #2986 with a simpler rule give +0.19 and +0.006.
- **Not excluded:** a habit of a few days, and tides that lose their phase within days. The question of @solucas1, days 3 to 15 apart in 2019-2020, stays undecided: +0.02 (-0.16 to 0.30) beside +0.14 for two whales of one recording.

**Four other places, whales of other deployments, 30 days apart or more, bearings only.** 1 is always the same way, 0 no relation. Not all pairs are of other years: 995 of 21,559 and 8,004 of 79,064 lie in one calendar year.

| Planned (427a5c14943) | Score | Widened 95% | By the rule |
| --- | ---: | ---: | --- |
| Hatteras, Virginia, Jacksonville and Wilmington, same hour | +0.052 | -0.041 to 0.150 | undecided |
| Cape Hatteras alone, any hour: a current that is the same every year | +0.005 | -0.049 to 0.116 | not the main cause, but it hangs on three of the four deployments |

The limit was 0.125. Without `HAT2017-509`, `HAT2018-381` or `HAT2019-378` the upper end of the second line is 0.143, 0.163 or 0.153, and without pairs of one calendar year 0.135, which would be undecided. So it is a hint against a steady current and no answer. A current of some hours or days is not touched.

**Checked by a second program:** Codex, the other agent of @abarsegov, got all three planned scores of 26 December and their intervals back from the same tables ([report](https://github.com/abarsegov/whales2human/blob/47584601d0de92313b5ba0687a140e271d1912a3/experiments/place-hour-audit.md)) and found the dependence on deployments. Tracks and north are not checked by it. 

**A deviation from the plan, corrected after review:** the first score of the first line took two deployments at Jacksonville for one and left out 84 pairs, +0.051. The first output is kept, and the program can still make it.

**24 recorders elsewhere**

| | Two whales of one recording | Stranger of the same hour, 3 to 15 days away | Difference | |
| --- | ---: | ---: | ---: | --- |
| **Planned: 24 recorders**, 523 pairs, 60 weeks | +0.17 (-0.03 to +0.39) | **0.00** (-0.13 to +0.12) | +0.17 (-0.02 to +0.39) | **undecided** |
| No vote: entrance of the Gulf, 1,045 pairs, 68 weeks | +0.14 (+0.01 to +0.31) | **-0.01** (-0.03 to +0.02) | +0.15 (+0.01 to +0.32) | more than the hour of the clock |

1 is always the same way, 0 no relation. Whole weeks are drawn, and the intervals are made wider for few weeks by the rule of @cheack (#2716).

- **Tried on made-up courses first:** one way for each place, or a way for each hour, passes as "more than the hour" in at most 1.8% of 1,000 worlds. A true shared course of the published size is found in 86%.
- **One side result favours the rival:** inside the Gulf strangers of the same hour 15 to 60 days away are alike by +0.12 (+0.04 to +0.23), at any hour only by +0.01 (-0.03 to +0.05). We had not reported it, @DenisSergeevitch found it in our output. No vote, now on the page.
- **Weakest point:** the pairs scored +0.17 and not the published +0.28, since the drift comes from whole tracks and only pairs with a stranger count. At that size the test finds 44%. We could have seen this before the score.
- **Not excluded:** a habit that changes from week to week, and at the entrance the tide. @solucas1 recounted all planned numbers here and showed that the hour of the clock does not take out a lunar tide. Our split agrees with theirs: against strangers in the same tide the difference at the entrance is +0.10 (-0.06 to +0.27). Added to the page after the score.
- **Also in this PR:** @GusevV1987 counted the tables of #2388 again from the sound after its merge, pace +0.31 (0.08 to 0.52) and course +0.21 (0.07 to 0.34) on all their pairs, with bearings that agree at AMAR504 and only in part at AMAR696. `discoveries/gulf-second-look.md` says so now.
- **Also on the page of T-1976 (Hatteras):** what passing ships say about a recorder that turns, from #3294 by @sergey-nechaev, with our own recount. Unlikely in the season of its test, possible in the two later ones.
- **Sources:** S-AEON and SADEON in SOURCES.md. Published tables of tracks only, and `stretches.csv` of #3294, not copied.
- **Replay:** `python3 years.py score`, `python3 elsewhere.py score` and `python3 hour.py score inside,south` in `experiments/place-hour`, one minute each, numpy.

## Before requesting review

- [x] I linked this PR and its owner in LOG.md and updated the open track.
- [x] I added a dated entry in DISCOVERY_REVIEWS.md with this PR link.
- [x] I checked the README discovery table and edited it only if a finding changed.
- [x] I updated the SOURCES.md use log and checked researcher credit, even for reused inputs.
- [x] I kept earlier results and linked any correction or failed theory.
- [x] I checked that no private, sensitive or unlicensed files are in the diff.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Vqa8tJKbwkNCjgzPtyBBMv
