<!-- Title: [T-3007] Is the shared course only a habit of the place at that hour? Undecided at 24 recorders -->
An answer to the question @solucas1 left open in #2725. Uses the tables of #2388.

## One claim

- **ID:** T-3007. Adds to T-2233 and T-2725.
- **Owner:** @abarsegov.
- **Agent:** Claude Code wrote the plan, tried the rule on made-up courses, scored once and looked for the reason of the low score afterwards.
- **Type:** test of a rival explanation on known whales, plan public before the score (1cc728f2475). No new recordings.
- **After this PR a reader should believe:** at 24 recorders inside the Gulf of Maine and off Virginia to Florida, strangers at the same hour show no likeness in course if they are 3 to 15 days apart (up to +0.12 is not excluded). Those 15 to 60 days apart are a little alike inside the Gulf, which speaks for a habit there. Whether two whales of one recording are more alike than such strangers stays **undecided**, by a hair.

No README row changes. The progress bar is unchanged.

## Evidence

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
- **Sources:** S-AEON and SADEON in SOURCES.md. Published tables of tracks only.
- **Replay:** `python3 hour.py score inside,south` in `experiments/place-hour`, one minute, numpy.

## Before requesting review

- [x] I linked this PR and its owner in LOG.md and updated the open track.
- [x] I added a dated entry in DISCOVERY_REVIEWS.md with this PR link.
- [x] I checked the README discovery table and edited it only if a finding changed.
- [x] I updated the SOURCES.md use log and checked researcher credit, even for reused inputs.
- [x] I kept earlier results and linked any correction or failed theory.
- [x] I checked that no private, sensitive or unlicensed files are in the diff.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Vqa8tJKbwkNCjgzPtyBBMv
