<!-- Title: [T-2388] A second look inside the Gulf of Maine: whales share a click pace there too, and their common course is less sure than we said (three overlooked recorders, frozen plans) -->
Builds on #2311, which builds on #2233 and #2310, and contains their commits. Please review those first.

## One claim

- **ID:** T-2388. Parents: T-2022, T-2233, T-2311.
- **Owner:** @abarsegov.
- **Agent:** Claude Code found that four recorders stored as WAV had been overlooked, froze three plans, scored each once and tried to break the results. @ponikarovskii recounted the pace from the table with an own program and got the same number, and so did @DenisSergeevitch for all three. Clicks and bearings have not been checked by a second person.
- **Type:** planned tests on recordings nobody here had read. Two of them repeat earlier tests by the old rules.
- **After this PR a reader should believe:** hunting whales of one recording share a click pace inside the Gulf of Maine too. Their common course there did not hold in a new sample, so the first number was probably too high. Taken together both likenesses are about equally strong.

It adds one row to the README table and qualifies the rows on the shared pace and on the common course inside the Gulf. The progress bar is unchanged.

## Evidence

- **Plans:** `experiments/aeon/again-plan.md` (655908d21), `experiments/who/way-again-plan.md` (64b1887ba), `experiments/aeon/again-pace-plan.md` (109da277b). Every limit stands in the text, as reviewers had asked for earlier.
- **Sample:** 1,014 whales in Jordan, Wilkinson and Georges Basin, 2021 to 2023. 218 recordings hold two or more, on 14 weeks with a scored pair.

| Test | Likeness, 95% | First try | By the rule |
| --- | ---: | ---: | --- |
| Click pace | **+0.40 (0.25 to 0.52)** | +0.24 (-0.08 to +0.46) | **held** |
| Common course | +0.24 (-0.08 to +0.41) | +0.37 (0.24 to 0.56) | **not confirmed** |
| Earlier course of a surely different whale | +0.24 (-0.09 to +0.52) | +0.27 (0.00 to 0.53) | **open**, as expected |

0 means no relation, +1 the same. Whole weeks are drawn.

- **Everything inside the Gulf together,** which is no new test: pace +0.30 (0.09 to 0.45), course +0.30 (0.14 to 0.43).
- **Tried to break the pace:** without any week +0.37 to +0.43. Every pair alike +0.31 (0.14 to 0.48). Whales 60 degrees apart or more +0.33 (0.14 to 0.45). Exactly two whales +0.36 (0.18 to 0.51). Loudness, noise and bearing taken out +0.34 to +0.39.
- **Moment or day?** Less the pace of whales 2 to 24 hours away, +0.06 (-0.13 to +0.27) is left. So it looks like a shared situation and not a reaction.
- **Counterexample:** Jordan Basin gave no likeness of pace in 2023, +0.01 (-0.45 to +0.48).
- **A third look came out empty:** two more recorders got a plan of their own (`experiments/aeon/third-plan.md`, d4c1eff36). 13 pairs in three weeks where ten weeks were needed, so no verdict. At one of them noise of the mooring spoiled the directions and whales were missed.
- **Weakest point:** one basin in one year gives nearly nine of ten pairs. The recorder in Wilkinson Basin ran together with one of the first try, so some males may have been heard at both.
- **What would refute it:** an unread year inside the Gulf with ten weeks or more and an interval below +0.2.
- **It does not need the two to be heard together** (@ponikarovskii): with one whale of each pair replaced by a whale heard 2 to 24 hours away the likeness is +0.40 against +0.32 for the real pairs, 165 pairs.
- **Sources:** S-AEON in SOURCES.md. Sizes and SHA-256 of the 218 recordings are in `experiments/aeon/again-sha256.csv`.
- **Replay:** `experiments/README.md#second-look-inside-the-gulf`, three minutes from the tables, about an hour from the audio. No manual step.

## Before requesting review

- [x] I linked this PR and its owner in LOG.md and updated the open track.
- [x] I added a dated entry in DISCOVERY_REVIEWS.md with this PR link.
- [x] I checked the README discovery table and edited it only if a finding changed.
- [x] I updated the SOURCES.md use log and checked researcher credit, even for reused inputs.
- [x] I kept earlier results and linked any correction or failed theory.
- [x] I checked that no private, sensitive or unlicensed files are in the diff.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Vqa8tJKbwkNCjgzPtyBBMv
