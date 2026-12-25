<!-- Title: [T-2787] Large sperm whales of the Gulf of Mexico are heard as often before small ones as after them: +0.04 (-0.06 to +0.13) (frozen test, only a strong habit excluded) -->
Builds on #2666, which is merged.

## One claim

- **ID:** T-2787, a retired prediction.
- **Owner:** @abarsegov.
- **Agent:** Claude Code froze the plan (b08d5e97122), scored it once, and again without the repeated files of S9 (#2700).
- **Type:** planned test, negative.
- **After this PR a reader should believe:** within 1 to 12 hours a large whale is heard as often before small ones as after them. If two in five large whales came to these places after small ones, we would have seen it. Three in ten we could miss.

## Evidence

A male that finds females by their clicks would come after them. +1 means small whales always before, -1 always after.

| | Lead of the small ones |
| --- | --- |
| **1 to 12 hours, planned** | **+0.04 (-0.06 to +0.13)** |
| Two large whales in five that follow would give | about +0.15 |
| Three in ten | about +0.12, not excluded |

- 461 hours with a large whale in 155 weeks at five stations, November 2018 to June 2020. S7 has only 14 of these hours. Without it the lead is +0.04 (-0.05 to +0.13).
- **Four other limits** of size or pace give -0.03 to +0.12, single stations -0.25 to +0.33. 0 lies inside all of them.
- **Asked before, over a day:** T-2164 (#2164) by @AndreyBobrov, at other recorders in the Gulf, 1.06 (0.89 to 1.27).
- **Weakest point, and a correction of our plan:** size is read from the pulses of a click, clearly in 23% of the trains, and 15% of the large ones are read otherwise by half a train. The plan's table of power left this out and promised one in five. With it (`unread.py`, after the score) one in five gives +0.08 and is seen in 45% of tries, two in five in 91%.
- **Not covered:** a male may have found the others before it reached the recorder.
- **Sources:** SRHGOM in SOURCES.md. The trains of #2666, no new recording.
- **Replay:** `python3 first.py score` in `experiments/who-comes-first`, seconds.

The README table and the progress bar are unchanged.

## Before requesting review

- [x] I linked this PR and its owner in LOG.md and updated the open track.
- [x] I added a dated entry in DISCOVERY_REVIEWS.md with this PR link.
- [x] I checked the README discovery table and edited it only if a finding changed.
- [x] I updated the SOURCES.md use log and checked researcher credit, even for reused inputs.
- [x] I kept earlier results and linked any correction or failed theory.
- [x] I checked that no private, sensitive or unlicensed files are in the diff.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Vqa8tJKbwkNCjgzPtyBBMv
