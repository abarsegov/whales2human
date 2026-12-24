<!-- Title: [T-2558] When one sperm whale leaves the surface, no other one leaves with it (1,002 whales on their way down, frozen test, a habit of 10% excluded) -->
Stands alone. It settles what #1523 left open.

## One claim

- **ID:** T-2558. Parent: T-1523.
- **Owner:** @abarsegov.
- **Agent:** Claude Code froze the plan, checked its power with the answer hidden, scored it once and tried to break it. No second person has checked it.
- **Type:** planned test, a failed prediction. T-1523 had used the same recordings with its own starts, so the whales are not new. The measure is.
- **After this PR a reader should believe:** off the US east coast a sperm whale's dive does not bring other whales in earshot of the recorder down with it. Not even one whale in ten has a follower within three minutes beyond chance.

No finding in the README table changes. The progress bar is unchanged.

## Evidence

- **Plan:** `experiments/dive-step/plan.md`, commit 1be807f59.
- **What is new:** #1523 took the first loud click for the start of a dive and was late in four cases of ten. A whale on its way down gives its depth with every surface echo. A line through these depths goes back to depth 0, and there is the moment it left, also if that was before the recording began. That gives 379 pairs instead of 36.

| Planned, scored once | Pairs within 3 min | Chance | For 100 whales, 95% | By the rule |
| --- | ---: | ---: | ---: | --- |
| All | 136 | 160.0 | **-2.4 (-6.7 to +2.5)** | **no habit of 10% or more** |

1,002 whales on 166 days, 379 pairs on 50 days. Whole days are drawn. Chance comes from the pairs 3 to 20 minutes apart in the same recordings.

- **Would it have been seen?** We laid real whales into other recordings, up to three minutes behind a whale there. 43% are noticed. With such followers a habit of 10% adds 3.3 to the score, and one of 20% is found in 90% of tries.
- **Tried to break it:** the program finds 83% of whales that leave together with another and 84% of those that do not, so chance is not set too high. Other windows, whales less than 1 km apart, best-known moments, any day left out: the ratio to chance stays between 0.64 and 1.08, every interval holds 1.
- **Weakest point:** with every day alike the ratio is 1.47 (0.92 to 2.33), because on days with one or two pairs 18 of 31 are within three minutes. The development season shows the opposite, 5 of 15. We found this after the score.
- **Not in this test:** companions less than 8 degrees apart as seen from the recorder, some 280 m at 2 km. Delays of more than three minutes. 93% of the pairs come from one place.
- **What would refute it:** new days on which more than one whale in ten has a follower within three minutes.
- **Sources:** SADEON in SOURCES.md, nothing new read.
- **Replay:** `experiments/README.md#diving-in-step`, five minutes from the published tables. No manual step.

## Before requesting review

- [x] I linked this PR and its owner in LOG.md and updated the open track.
- [x] I added a dated entry in DISCOVERY_REVIEWS.md with this PR link.
- [x] I checked the README discovery table and edited it only if a finding changed.
- [x] I updated the SOURCES.md use log and checked researcher credit, even for reused inputs.
- [x] I kept earlier results and linked any correction or failed theory.
- [x] I checked that no private, sensitive or unlicensed files are in the diff.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Vqa8tJKbwkNCjgzPtyBBMv
