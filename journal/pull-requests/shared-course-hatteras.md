<!-- Title: [T-1976] Whales that hunt off Cape Hatteras shared a course too, in one season (planned test) -->
Extends #1254. Follows the failed test in #1782 and contains its commits, because it repeats that test with the same program. Best reviewed after #1782.

## One claim

- **ID:** T-1976. Parents: T-1254 and T-1782.
- **Owner:** @abarsegov
- **Agent:** Claude Code wrote the plan, processed the recordings, scored them once and tried to break the result. @siriusfreak recounted every number from the tables. The wording was then narrowed.
- **Type:** planned test on recordings that nobody had searched for whales.
- **After this PR a reader should believe:** a common course of hunting whales also held in a planned test off Cape Hatteras, in one season and for whales on the same side of the recorder. One of two planned tests outside the first site failed and one held.

The README row of the shared course now says so. The progress bar is unchanged, because a common course is a shared situation and no evidence that one whale listens to another.

## Evidence

- **Prediction:** two whales that click at the same time drift the same way round a recorder when they are on the same side of it, and opposite ways on opposite sides. Directions only, no distance.
- **Plan:** `experiments/adeon/far-first-plan.md`, commit 830f7746, before any direction of this season was computed. Two additions before the score, both dated in the plan. The measure is that of #1782, not one line changed.
- **Data:** VAC, HAT, JAX and CHB, December 2017 to November 2018, 7,285 recordings, all listed with size and MD5.
- **Result:** +0.56 (0.22 to 0.88) from 77 pairs on 15 station-days, 12 of them above 0. Whales of other days in the same directions stay below +0.23 in 95% of draws, p .0005. Both planned conditions are met. Every day counted the same: +0.59 (0.22 to 0.90).
- **Both planned tests together:** +0.25 (0.06 to 0.51) from 189 pairs on 44 station-days. Without Hatteras +0.01 (-0.17 to 0.24).
- **Vertical wrong by 10 degrees, six ways:** +0.38 to +0.58, and every one meets both planned conditions. In the first test (#1782) one of six would have turned the verdict.
- **Tried to break it, after the score:** one whale heard in two directions is unlikely (four pairs are open), the two whales of a pair drift at different rates, and they click as sperm whales do. A turning recorder is not excluded, because no pair lies on opposite sides.
- **Weakest points:** 15 station-days is the least the plan allows. HAT gives 13 of them, and 63 of 77 pairs come from two weeks. The Gulf Stream passes there. With usual currents of an ocean model, whales that swim at random reach +0.56 in 4.2% of draws at 50 m depth and in 0.1% deeper, so it is not ruled out. The model has no tides and one value a day, so it says nothing of a current that lasts some hours.
- **Added after review:** whales of different recordings up to two hours apart are alike too, at Hatteras and Virginia canyons, +0.27 to +0.42. So it lasts for hours. Without distances the second whale can be the first one again.
- **Sources:** SADEON and SHYCOM in SOURCES.md. No audio included.
- **Replay:** `experiments/README.md#shared-course-off-hatteras`, five minutes from the tables. No manual step.

Virginia canyons stay unclear: +0.04 on the days of the first test, +0.26 on all days of that season, +0.64 a year later.

## Before requesting review

- [x] I linked this PR and its owner in LOG.md and updated the open track.
- [x] I added a dated entry in DISCOVERY_REVIEWS.md with this PR link.
- [x] I checked the README discovery table and edited it only if a finding changed.
- [x] I updated the SOURCES.md use log and checked researcher credit, even for reused inputs.
- [x] I kept earlier results and linked any correction or failed theory.
- [x] I checked that no private, sensitive or unlicensed files are in the diff.


🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Vqa8tJKbwkNCjgzPtyBBMv
