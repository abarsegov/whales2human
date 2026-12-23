<!-- Title: [T-2310] A whale's own earlier clicks foretell its pace, and another whale's add nothing (frozen test, two seasons) -->
Builds on #2022 and contains its commits. Please review that one first.

## One claim

- **ID:** T-2310. Parent: T-2022.
- **Owner:** @abarsegov.
- **Agent:** Claude Code found the pattern in one year, froze the plan, scored it once and tried to break it. No second person has checked it.
- **Type:** planned test. The paces were known before. Which whale is which was not known to anyone when the plan was frozen.
- **After this PR a reader should believe:** at the entrance of the Gulf of Maine another whale's click pace foretells the pace of a whale an hour later, but adds little or nothing to that whale's own earlier pace.

This is the question of the project, what a whale's sound tells beyond the other whale's own past, for one behaviour at one place. It adds one row to the README table. The progress bar is unchanged, since it speaks against a listener.

## Evidence

- **What is new:** large males are known again from one recording to the next by the spacing of the pulses in their clicks. Two whales in one recording have the same spacing in 8% of pairs, whales 12 to 90 minutes apart in 29%.
- **Plan:** `experiments/who/plan.md`, commit 40f657240, before any spacing of the test seasons was computed.

| Rule, in this order | 2023 to 2025 | |
| --- | --- | --- |
| 1. Whales are known again | +21 points (16 to 28) | **held** |
| 2. Another whale's pace 12 to 90 minutes earlier foretells the pace | +0.25 (+0.02 to +0.45), 488 whales | **held** |
| 3. Its own earlier pace tells more, both known | +0.74 more (+0.38 to +0.98), 144 whales | **held** |
| 4. What another whale adds to the own past | **-0.05 (-0.21 to +0.15)** | little or nothing, the upper end is below the 0.2 of the plan |

0 is no relation, 1 means the pace is kept in full. 95% intervals, whole weeks drawn, every foretold whale counts once.

- **Three seasons together**, one of them explored: another whale adds -0.02 (-0.12 to +0.11), 324 whales.
- **Strongest rival:** the own past could be fresher or heard better. With both pasts from one and the same earlier recording, three seasons, its own gives +0.75 (0.57 to 0.89) and another's -0.03 (-0.15 to +0.13).
- **Could it have seen something?** A planted share of 0.25 is found in 94% of trials.
- **Counterexample, nearly:** 0.8 to 3 hours earlier another whale adds +0.14 (-0.04 to +0.29).
- **A second frozen question failed:** in 2022 males of one recording were closer in size than males of the same days. In 2023 to 2025 by 4 points only (-4 to +12), not confirmed.
- **A third plan, six recorders inside the Gulf of Maine:** whales are known again there too, but another whale's earlier pace alone foretells nothing, -0.08 (-0.37 to +0.21). Rule 2 failed, so rules 3 and 4 get no verdict there. Read all the same, another whale adds -0.02 (-0.17 to +0.14) to the own past.
- **Weakest points:** half of the whales have no clear spacing and are left out. Of two whales with one spacing 20 to 30% agree by chance. One place, large males only. A forecast is no proof that nobody listens.
- **What would refute it:** recognised or tagged whales whose pace moves towards a neighbour's, beyond their own earlier pace.
- **Sources:** S-AEONP in SOURCES.md, NOAA audio read again. None included.
- **Replay:** `experiments/README.md#whose-past-foretells-the-pace`, three minutes from the tables. No manual step.

## Before requesting review

- [x] I linked this PR and its owner in LOG.md and updated the open track.
- [x] I added a dated entry in DISCOVERY_REVIEWS.md with this PR link.
- [x] I checked the README discovery table and edited it only if a finding changed.
- [x] I updated the SOURCES.md use log and checked researcher credit, even for reused inputs.
- [x] I kept earlier results and linked any correction or failed theory.
- [x] I checked that no private, sensitive or unlicensed files are in the diff.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Vqa8tJKbwkNCjgzPtyBBMv
