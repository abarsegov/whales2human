<!-- Title: [T-2719] A whale that starts to click does not take up the pace of the one already heard, in the Gulf of Mexico (655 newcomers, frozen test, a tenth excluded) -->
Builds on #2560 (merged). It closes a hint of #2325.

## One claim

- **ID:** new track. Parent: T-2560.
- **Owner:** @abarsegov.
- **Agent:** Claude Code froze the plan, checked its power with the answer hidden, scored it once, tried to find an effect anyway and wrote a second program without shared code. No person has checked it yet.
- **Type:** planned test, a failed prediction. The tables are those of #2560. Nobody had looked at who came first.
- **After this PR a reader should believe:** when a sperm whale of the Gulf of Mexico starts to click while another is already heard, its pace does not move towards the other's within one to three minutes. Taking over a tenth of the pace is excluded, a twentieth is open.

No finding changes and the progress bar stays.

## Evidence

- **Plan:** `experiments/newcomers-gulf/plan.md`, commit c1a7f6a5b.
- **Measure:** how far the newcomer's later pace moves towards the first whale's present pace, less how far the first whale's moves towards the newcomer's. 1 is the whole way. What both share at the same moments drops out.

| Planned, scored once, every newcomer alike | Index less chance (95%) | By the rule |
| --- | ---: | --- |
| The whale heard now | **-0.02 (-0.07 to +0.02)** | not shown, 10% excluded |
| Heard now less a whale already silent | **+0.02 (-0.03 to +0.06)** | not shown |

655 newcomers, 1,764 pairs, 32 days. Whole days are drawn. Chance comes from first whales of other days.

- **Would it have been seen?** A newcomer that takes over 10% of the pace is seen in 96% of tries, 5% in 50%.
- **The hint it closes:** in the Atlantic (#2325) one of four ways to weigh the days gave +0.11 (0.02 to 0.19), found after the score. The same reading gives -0.09 (-0.19 to 0.00) here.
- **A control for later tests:** whales that had fallen silent up to two hours before, moved in time as if they clicked now. A newcomer that only settles into the pace of the hour would seem to follow them too.
- **Tried to find it anyway:** other delays, only the first ten minutes, one first whale or many, nobody heard before, only even tracks. Nothing stands out. After four to six minutes a tenth stays possible, +0.05 (-0.01 to +0.13).
- **Weakest point:** four days hold 63% of the pairs, and the hours of 2018 are those of #2560. If both whales move towards each other equally, the index is 0.
- **What would refute it:** new days on which newcomers move by a tenth or more towards whales that click and not towards whales that have stopped.
- **Also here:** two small corrections to #2560 that @DenisSergeevitch asked for, the wording of its index row and two tracks that look like a machine.
- **Sources:** S1812G in SOURCES.md, nothing new read.
- **Replay:** `experiments/newcomers-gulf/README.md`, three minutes from the published tables. No manual step.

## Before requesting review

- [x] I linked this PR and its owner in LOG.md and updated the open track.
- [x] I added a dated entry in DISCOVERY_REVIEWS.md with this PR link.
- [x] I checked the README discovery table and edited it only if a finding changed.
- [x] I updated the SOURCES.md use log and checked researcher credit, even for reused inputs.
- [x] I kept earlier results and linked any correction or failed theory.
- [x] I checked that no private, sensitive or unlicensed files are in the diff.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Vqa8tJKbwkNCjgzPtyBBMv
