<!-- Title: [NEW] Inside the Gulf of Maine whales share a way that lasts beyond one whale: two planned tests held on known recordings -->
## One claim

- **ID:** new track. It answers a question that T-2233 ([#2233](https://github.com/DenisSergeevitch/whales2human/pull/2233)) had left open.
- **Owner:** @abarsegov.
- **Agent:** Claude Code chose the question, wrote the plans and programs, scored each once and tried to break the result.
- **Type:** new finding from recordings used before.
- **After this PR a reader should believe:** whales heard 12 to 90 minutes apart inside the Gulf of Maine tend to go the same way even when they are surely two whales, though less than one whale and itself. New whales have to confirm it.

## Evidence

T-2233 says of the common way there: "either a situation lasts for hours, or the same whales are heard again. This test cannot tell the two apart." Now there are two marks that can, and they do not depend on each other.

| Pairs in two recordings, 12 to 90 minutes apart | Likeness (95%) | Whales of other days as high | Pairs, dates |
| --- | ---: | ---: | ---: |
| **1. Too far apart to be one whale at 2 m/s** | **+0.23 (0.05 to 0.40)** | 0 of 2,000 | 925 on 67 |
| **2. Two whales by the pulses in their clicks** | **+0.24 (0.02 to 0.44)** | 0 of 2,000 | 634 on 47 |
| Two by either mark, no test of its own | +0.23 (0.08 to 0.38) | 0 of 2,000 | 1,389 on 75 |
| One whale and itself, by its pulses, no test | +0.56 (0.40 to 0.73) | | 305 on 45 |

0 means no relation, 1 always the same way.

- **Plans** public before each score: [first](https://github.com/abarsegov/whales2human/commit/d30eedd85f4), [second](https://github.com/abarsegov/whales2human/commit/11830e0e661). Each was scored a few seconds later, so the order rests on our own time stamps.
- **Already seen:** the likeness of all such pairs together, +0.27 within an hour. Not seen: the split into one whale and two. So this is a rule fixed beforehand on known whales, no confirmation on new encounters.
- **Why a second plan:** our own attack on the first score looked like one whale taken for two by a wrong distance. The pulses say no: 5% of the pairs that are two by place have one spacing, and so have 6% of whales heard together, which are surely two.
- **Units:** stretches of up to seven dates, drawn again, widened for few and unequal ones. The first test is worth 25 equal stretches, the second 16.
- **Turning recorder:** pairs less and more than 90 degrees apart would add up to 0. They add up to +0.43 (0.07 to 0.77), and none of 1,200 made-up turning recorders comes as high. Thought of after the scores.

**Weak:** half of the pairs of the first test are up to 22 minutes apart, and beyond half an hour no part is sure by itself. Jordan Basin alone gives +0.19 (-0.07 to 0.41). The second test without its heaviest stretch gives -0.02 as its lower end. Ships confirm the distances up to 4.6 km only.

**Data:** a [table by @lemonleks](https://github.com/lemonleks/whales2human/tree/788f900dd6b/experiments/whale-distances) from the [AEON recordings](https://github.com/DenisSergeevitch/whales2human/blob/main/SOURCES.md#s-aeon-aeon-recordings), partly made from our tracks, linked and not copied. Our tables of pulse spacings, on main. No recording read.

**Commands** (Python 3.11, numpy, scipy), in `experiments/gulf-other-whales`, with `D` the path of `distances.csv`: `python3 other_whales.py score $D`, then `python3 marks.py score $D`. Seconds each. Expect `THE WAY LASTS BEYOND ONE WHALE` twice.

**Also in this branch:** `experiments/gulf-course-new-dates`, the frozen plan of the next test, whether water alone can make the common way. It waits for new whales and has no result. The programs here use its rules for a pair and a likeness.

**Claim limit.** Something that several whales share points them one way for up to an hour or so. Food, water that flows one way for that long, and a way kept by a group all fit. No listening is shown. The progress bar is unchanged.

## Before requesting review

- [x] I linked this PR and its owner in LOG.md and updated the open track.
- [x] I added a dated entry in DISCOVERY_REVIEWS.md with this PR link and what changed or “No discovery changed.”
- [x] I checked the README discovery table and edited it only if a finding changed.
- [x] I updated the SOURCES.md use log and checked researcher credit, even for reused inputs.
- [x] I kept earlier results and linked any correction or failed theory.
- [x] I checked that no private, sensitive or unlicensed files are in the diff.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Vqa8tJKbwkNCjgzPtyBBMv
