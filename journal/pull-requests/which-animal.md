<!-- Title: [T-3035] Without the days of other animals hunting whales still share course and pace. "Going down or up" is no longer sure, and one test of shared depth no longer passes -->
A correction of our own findings in #2097 and #1257, and a check of six others. It uses the kinds of days from #2986 by @lemonleks, copied with credit, and needs no open PR to be merged first.

## One claim

- **ID:** T-3035. Corrects T-2097 and T-1257. Checks T-1254, T-1256, T-1976, T-1978, T-2559 and T-2564.
- **Owner:** @abarsegov.
- **Agent:** Claude Code froze the plan with counts and power only (7fa5c992ee9), scored, planned a second step with a prediction for a season that had no part in the first (0afb2362572), and scored that, then a third for the clicks in company. All of it was scored again after #2986 corrected its kinds of days, by a plan public before (d13ad6b4999). These are the new numbers, the first ones are kept.
- **Type:** check for other animals on known whales and days. No new recordings.
- **After this PR a reader should believe:** shared course, shared pace, "side by side" and the faster clicks in company off the coast are not made by pilot whales or dolphins on a few days. Shared depth stands on other seasons and sites, but its first planned test, 2019-2020, no longer passes. The likeness in "going down or up" owes about half of its size to such days, and whether it is there without them depends on whose tracks are used: one set in three passes. It is undecided.

**Two README rows change:** "What hunting whales share lasts an hour or two" now names three likenesses, and the fourth as no longer sure. "Hunting whales share a depth, at one site" says that its planned test no longer passes. The progress bar is unchanged.

## Evidence

We told species by rhythm and pitch only. @lemonleks has sorted the days by the pulses inside the clicks, by pitch and by JASCO's hourly list. A day counts as doubtful if they call it `other`, now only with four whales or more, or if JASCO marks pilot whales.

| Finding | All days | Without doubtful days | Weight left out |
| --- | ---: | ---: | ---: |
| Course, Blake Escarpment 2019-2020 and 2017-2018, m²/s² | +0.17, +0.42 | +0.18 (0.06 to 0.27), +0.42 (0.33 to 0.51) | 8%, 2% |
| Side by side | -0.50 | -0.50 (-0.63 to -0.16) | 22% |
| Pace, Savannah Deep and Wilmington | +0.59 | +0.61 (0.36 to 0.80) | 14% |
| Depth in one minute | +0.36 | +0.37 (0.15 to 0.90) | 6% |
| Depth of a later whale | +0.29 | +0.29 (0.23 to 0.43) | 5% |
| Depth, Savannah Deep and Wilmington | +0.43 | +0.39 (0.21 to 0.59) | 29% |
| **Down or up together** | **+0.15** | **+0.07 (0.02 to 0.14)** | **6%** |

- **Shared depth, a condition we had forgotten:** its plan asked that the likeness stays when the part explained by range is taken out. Without the doubtful days it does not: +0.07 (-0.01 to 0.29), before +0.17 (0.04 to 0.50). @lemonleks found it ([comment](https://github.com/DenisSergeevitch/whales2human/pull/2986#issuecomment-8073860693)). 2017-2018 keeps +0.18 (0.12 to 0.40), and Savannah Deep and Wilmington their planned test. Course, pace and side by side had a second condition too, and pass it.
- **Down or up, the whole published test again:** +0.063 (0.00 to 0.13), on the line. Whales three days apart reach +0.062 by chance with the 100 draws of our plan and +0.067 with 1,000. By the letter of the plan that is "holds". We do not take it, since the margin is smaller than the noise of the draws.
- **With the shape and vertical by @lemonleks it holds** without those days: +0.105 (0.03 to 0.23), chance +0.07, on the tracks of #3016. The echoes do not tell which vertical is right. So the verdict is undecided, not refuted.
- **On a third set of tracks it does not hold.** @GusevV1987 ran the planned seasons on clicks, tracker and verticals of their own, by a plan of their own: -0.02 (-0.12 to 0.07) without the doubtful days, +0.12 (0.01 to 0.25) with them. That excludes the published +0.15, not a small likeness.
- **It leans on few days.** None of 2,000 random choices of days with as much weight brings the score so low.
- **2018-2019 does not decide.** We had foretold a fall beyond chance. It falls from +0.19 to +0.14, as low after 8% of random choices, and our limit was 5%. With the first kinds of days it had passed, 4%.
- **Faster clicks in company off Virginia to Florida (T-2564)** do not rest on other animals, by a third step planned in d84876b5ef0: -2.5% (-4.0 to -1.3) for each doubling without the doubtful days, -2.3% with them. The doubt about lost slow whales (#2903) stays.
- **Off Cape Hatteras and Jacksonville** there is no doubtful day.
- **A correction before opening:** our first draft said "taken back". The check with the other vertical came after that and changed it.
- **Weakest point:** besides the open vertical, the kind is one for a whole day, by a draft that may still change. Two versions of it have given nearly the same scores. In 2017-2018 only JASCO's list can tell. A wrong label costs weight and does not make a finding look better.
- **We cannot say why:** pilot whales that dive together, sperm whales that move together while pilot whales are near, or poor depths on such days.
- **Not covered:** the Gulf of Maine and the Gulf of Mexico.
- **Sources:** SADEON and SADEONP in SOURCES.md, no recording read again.
- **Replay:** `experiments/README.md#were-they-sperm-whales`, ten minutes, numpy, no sound.

## Before requesting review

- [x] I linked this PR and its owner in LOG.md and updated the open track.
- [x] I added a dated entry in DISCOVERY_REVIEWS.md with this PR link.
- [x] I checked the README discovery table and edited it only if a finding changed.
- [x] I updated the SOURCES.md use log and checked researcher credit, even for reused inputs.
- [x] I kept earlier results and linked any correction or failed theory.
- [x] I checked that no private, sensitive or unlicensed files are in the diff.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Vqa8tJKbwkNCjgzPtyBBMv
