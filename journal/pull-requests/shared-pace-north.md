<!-- Title: [T-2022] At the entrance to the Gulf of Maine, too, whales heard within hours share a click pace. Inside the Gulf the first try did not confirm it, a second one did -->
Extends #1978 to another network and contains its commits. Best reviewed after #1782 and #1978.

## One claim

- **ID:** T-2022. Parents: T-1978, T-1254. Related: T-1675, T-1863.
- **Owner:** @abarsegov. AEON was brought into the project by @yesetsissenov.
- **Agent:** Claude Code wrote the plans, streamed the recordings, scored each test once and tried to break the result. @siriusfreak recounted the numbers from the tables. The wording was then corrected.
- **Type:** planned tests on a network not used for this question before.
- **After this PR a reader should believe:** the common click pace of whales heard at one place within hours is no peculiarity of the southern recorders. At the Northeast Channel it held in each of three years. At three more recorders inside the Gulf a [later planned test](https://github.com/abarsegov/whales2human/blob/claude/gulf-again/discoveries/gulf-second-look.md) held, +0.40 (0.25 to 0.52). The first one at four places inside had not confirmed it, +0.24 (-0.08 to 0.46). A common course was not confirmed at the channel, and a neighbour's clicks add nothing measurable to the forecast of a whale's next pace.

It extends the README row of the shared pace. The progress bar is unchanged, because a common pace is a shared situation and no evidence that one whale listens to another.

## Evidence

- **Plans:** `experiments/aeon/plan.md`, commit cac7c8956, before any pair was formed. `experiments/aeon/sides-plan.md`, commit 31c557c0f, and its last part, commit c5db1ddd1, each before its score. All programs and settings come from ADEON unchanged.
- **Data for the first three plans:** five AEON recorders, December 2020 to April 2025. 611 recordings with a scored pair, pinned by SHA-256.

| Northeast Channel | Shared pace | Shared course | Forecast with neighbours, frozen weights |
| --- | --- | --- | --- |
| 2023 | **+0.26 (0.15 to 0.40)** | +0.01 (-0.14 to 0.24) | 11% more error |
| 2022 | **+0.39 (0.26 to 0.53)** | +0.16 (-0.01 to 0.36) | 4% more error |
| 2024 to 2025 | **+0.36 (0.16 to 0.51)** | 0.00 (-0.16 to 0.15) | 11% more error |

1 is always the same pace, 0 no relation. Whole weeks are drawn for the intervals, 850 pairs of pace and 1,050 of course. Whales of other days score as high as the pace in at most 0.05% of draws. The votes of 2022 and 2024 were on whales less than 90 degrees apart, +0.41 and +0.37.

**Added on 2026-12-23, inside the Gulf:** `experiments/aeon/inner-plan.md`, commit e7de3f6cc, before any whale at these places was tracked. Five recorders, 1,757 whales, scored once. We expected the pace to hold and the course not to. It came out the other way round.

| Inside the Gulf | Likeness | Verdict |
| --- | --- | --- |
| Pace | +0.24 (-0.08 to 0.46), 208 pairs | **Not confirmed** |
| Course | +0.37 (0.24 to 0.56), 238 pairs | **Held** |

Jordan Basin gives two thirds of the pairs of pace and shows none (+0.01, -0.45 to 0.48). The course gets a test of its own on other seasons, in another pull request.

- **The extra error is not a harm done by neighbours.** The frozen rule also trusts the own pace less, and that alone costs 8 to 14%. With weights fitted to these whales neighbours take off 0 to 1.5%.
- **A lead that failed.** In 2023 only whales on one side of the recorder were alike. Two planned tests on other years did not confirm it: +0.26 (-0.01 to 0.55) and +0.05 (-0.26 to 0.31). Dropped by the rule of the plan.
- **No verdict:** Wilmington 2021 and the second AEON site have too few recordings with two whales.
- **Tried to break it:** noise, loudness, number of whales and time of day all taken out leave +0.21 (0.13 to 0.29). Only slow clickers +0.29 (0.19 to 0.40), a weak check against pilot whales. As in #1978, being heard together adds nothing: -0.02 (-0.08 to 0.06) against whales of other recordings up to 1.5 hours away, both 12 degrees apart or more. After six hours the likeness is gone.
- **Weakest points:** one place holds the finding, four others did not confirm it. The same food would explain a common pace. The course is hard to see for far whales: a common course in half of the recordings would have shown, in a third not. The array of 2024 needed a simpler fit, checked on the other recorders.
- **Sources:** S-AEONP in SOURCES.md. No audio included. The dates overlap with those held out in #1863, which asks about single clicks. We did not look at that.
- **Replay:** `experiments/README.md#click-pace-in-the-gulf-of-maine`, ten minutes from the tables. No manual step.

## Before requesting review

- [x] I linked this PR and its owner in LOG.md and updated the open track.
- [x] I added a dated entry in DISCOVERY_REVIEWS.md with this PR link.
- [x] I checked the README discovery table and edited it only if a finding changed.
- [x] I updated the SOURCES.md use log and checked researcher credit, even for reused inputs.
- [x] I kept earlier results and linked any correction or failed theory.
- [x] I checked that no private, sensitive or unlicensed files are in the diff.


🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Vqa8tJKbwkNCjgzPtyBBMv
