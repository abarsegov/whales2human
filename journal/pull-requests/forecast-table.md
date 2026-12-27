<!-- Title: [T-2331] What one hunting whale's clicks tell about another's next minutes: how deep, and hardly anything else (one rule for four behaviours) -->
It builds on #2272, #2273 and #2325, which are merged. New here: `discoveries/neighbour-forecast.md` and `experiments/forecast/`.

## One claim

- **ID:** T-2331. Parents: T-1254, T-1257, T-1978, T-2022.
- **Owner:** @abarsegov.
- **Agent:** Claude Code froze the plan, scored it once and tried to break it. @siriusfreak recounted the first plan with a second program. The learner is unchecked by others.
- **Type:** planned measurement on seasons used before for related questions. Sizes, no independent discovery.
- **After this PR a reader should believe:** the clicks of one hunting whale take away about a fifth of the squared error in the forecast of another's depth. For its sideways speed, click pace and speed up or down no help is shown. Beside the whale's own last two minutes they add next to nothing.

It adds one row to the README table and qualifies the pages on shared course and shared pace. The progress bar is unchanged.

## Evidence

- **Plans:** `experiments/forecast/plan.md`, commit 9d6310826, and `learn-plan.md`, commit 1cc4a8e3f. Strengths fitted on 2018 to 2020 and 2022, scored on the other seasons and places.

| Part of the squared error that goes | One other whale | Its own last two minutes | What the other adds to its own |
| --- | ---: | ---: | ---: |
| **Depth** | **+21.3% (7.8 to 35.0)** | +85.1% | +1.4% (0.5 to 2.4) |
| Sideways speed | +1.8% (-2.2 to 6.4) | +10.6% | +1.4% (-0.8 to 3.9) |
| Click pace | +0.5% (-3.4 to 4.2) | +36.8% | -0.4% (-1.5 to 0.7) |
| Speed up or down | -1.6% (-5.7 to 1.6) | +23.3% | -0.2% (-0.6 to 0.1) |

- **Against our expectation:** we had foretold that course and pace would help too. They are alike between whales, but too weakly to forecast with.
- **A reaction would have shown:** a planted whale that moves a fifth of the way to its companion adds 9.0, 8.8, 10.5 and 5.1%, in the order of the table. All upper ends lie below. This holds for the straight line. The learner leaves the same reaction open for both speeds.
- **Not only straight lines:** decision trees that see all numbers of all companions do no better than trees that see whales of another day in their place: -0.1% (-0.3 to 0.1), -0.1% (-7.2 to 5.6), 0.0% (-0.9 to 1.0) and -0.9% (-7.5 to 5.4), in the order of the table. Three kinds of planted reaction are excluded for depth and pace. The other two stay open.
- **Corrected after review:** the frozen program had used bearings of the foretold minutes, and the 3.5 km held for whole tracks and not for each minute. Without both the depth is +23.6% (10.5 to 37.2), and no verdict of the first plan changes. The learner's exclusion for the sideways speed is taken back: +3.7% (-3.2 to 11.3) is too near the planted 12.0%.
- **Corrected on 27 December:** directions on both sides of 180 degrees had been averaged as plain numbers, found by our Codex agent. First published were depth +21.1% (7.4 to 34.9) and sideways speed +1.4% (-2.6 to 5.9). No verdict changes. One of 55 intervals leaves 0: with every day alike the sideways speed gets +7.4% (0.1 to 13.2). The table above, the summary, the figure and the first table of the page show the mended numbers (`experiments/forecast/corrected`). The first table is kept in the page for comparison. Planted reactions and the learner's numbers here are as first published.
- **A second fault, corrected on 27 December:** about half of the recordings that began exactly 20 minutes earlier were lost, because hours were compared as rounded numbers: 2,130 of 4,709 pairs for the pace, 58 to 60% for the other three (`experiments/forecast/clock_count.py`). Our Codex agent found it. With whole seconds every number from another whale of the same minutes stays the same to the last digit. Only the side rows on earlier whales change, and one is taken back: an earlier whale alone is not shown to foretell the pace, +2.5% (-2.3 to 7.0), first published +4.0% (0.1 to 7.8). Over 40 random draws the interval stays above 0 in 2 with the right window and in 30 with the old one.
- **A trap:** beside the own past, whales heard 20 to 90 minutes earlier do help with the pace, +2.9% (1.6 to 4.2). It fits the same whale heard again: +4.9% from the same bearing, -0.3% from the other side. Nobody knew the whales, so shared conditions in one direction are not ruled out.
- **Tried to break it:** the +1.4% for the depth is the whale's own movement. With its own speed up or down in the forecast 0.1% is left. With the usual depth at each distance taken out, one whale still tells +16.1% (2.7 to 28.4) of the depth. Without the heaviest day +22%, every forecast alike +21%, every day alike +35%.
- **Counterexample:** the season 2019-2020 alone gives +19% (-7 to 41) for the depth.
- **Weakest point:** 3,437 of the 3,439 depth forecasts come from Blake Escarpment. Only the last minutes were used, so a reaction within seconds or a rare one would not show.
- **What would refute it:** a forecast fixed in advance that takes away more than a twentieth of the error with another whale's clicks, beside the whale's own last two minutes with its speed.
- **Sources:** SADEON and S-AEON in SOURCES.md, no new audio.
- **The hygiene check names three tables, and that is a false alarm.** `experiments/forecast/2017-2018.csv.gz`, `2018-2019.csv.gz` and `2019-2020.csv.gz` were made in this pull request. T-2576, merged since, took them from here and lists them as its external inputs, so the check sees a match.
- **Replay:** `experiments/README.md#one-table-of-forecasts`, half a minute from the tables, eight for the 40 draws, ten for the learner. No manual step.

## Before requesting review

- [x] I linked this PR and its owner in LOG.md and updated the open track.
- [x] I added a dated entry in DISCOVERY_REVIEWS.md with this PR link.
- [x] I checked the README discovery table and edited it only if a finding changed.
- [x] I updated the SOURCES.md use log and checked researcher credit, even for reused inputs.
- [x] I kept earlier results and linked any correction or failed theory.
- [x] I checked that no private, sensitive or unlicensed files are in the diff.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Vqa8tJKbwkNCjgzPtyBBMv
