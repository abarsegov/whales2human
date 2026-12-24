<!-- Title: [T-2325] A hunting whale is not shown to follow the whale ahead, the one behind or the one that was there first (frozen tests, 15% of the pace excluded under the planned weighting only) -->
Builds on #2273 and contains its commits. Please review that first. New here: `theories/failed/ahead-or-behind.md` and `experiments/leaders/`.

## One claim

- **ID:** T-2325. Parents: T-2295, T-1978, T-2022.
- **Owner:** @abarsegov. The comparison is the idea of @Anarh2404 in #2295.
- **Agent:** Claude Code froze the plan, scored it once and tried to break it. @siriusfreak recounted both pace tests with an own program, @Anarh2404 checked the dives.
- **Type:** three planned tests, with negative results.
- **After this PR a reader should believe:** of two hunting whales one ahead of the other, neither is shown to take up the click pace of its companion within three minutes, 15% or more is excluded under the planned weighting only, and the one behind does not copy half of the dive of the one ahead. A newcomer does not clearly take up the pace of the whale already heard.

The README table and the progress bar are unchanged.

## Evidence

- **Plan:** `experiments/leaders/plan.md`, commit 9fbfbfad2, and `experiments/leaders/newcomer-plan.md`, commit bf1b4d67a.
- **Why this comparison:** hunting whales share pace, course and depth, so one foretells another without any listening. Asking whether A repeats B more than B repeats A, at the same two moments, lets the shared part drop out. A sperm whale clicks forward in a narrow beam, so the whale ahead hears the one behind best. If whales took up what they hear, it would follow.

| Planned | Result (95%) | What following would give |
| --- | --- | --- |
| Pace, 1 to 3 minutes later, 745 pairs on 123 days | **0.00 (-0.06 to +0.06)** | 0.11 if one whale takes over 15%, seen in 95% of tries |
| Pace of a newcomer towards the whale heard first, 1,020 pairs on 128 days | **+0.03 (-0.05 to +0.08)** | 0.15 if it takes over 15%, seen in 98% of tries |
| Dive, program of #2295 with 2018-2019 added, 296 pair-minutes on 20 station-days | **+0.06 (-0.12 to +0.37)** | +0.45 if the whale behind copies half |

- **Tried to break it:** for front and rear 21 other choices of limits, lags and measures give -0.11 to +0.05, every interval holds 0. The weight of a day matters. With every day alike, front and rear give 0.00 (-0.12 to +0.12) or -0.03 (-0.13 to +0.06), the newcomer +0.05 (-0.08 to +0.17) or +0.11 (0.02 to 0.19), depending on how the days are averaged. 15% then stays possible in both tests. Two subsets of the newcomers lean to following: the other ADEON sites +0.11 (0.02 to 0.25), p .008, 60 pairs, and recordings with five whales or more +0.07 (0.02 to 0.15), p .010. They decide nothing.
- **A trap we fell into:** comparing the first half of a recording with the second gave -0.11 (-0.17 to -0.04) in development. The whale ahead swims away and fades, so its halves are not at the same times. With equal times it vanished.
- **Weakest point:** two whales that follow each other equally give 0. "Ahead" is meant along the course of the group, and nobody measured the beam or what each whale heard.
- **What would refute it:** two tagged whales of one group in which the pace of one goes with the level at which it hears the other.
- **The dives are mostly a repeat:** 255 of the 296 pair-minutes were already scored in #2295.
- **Overlap:** all recordings were used before for other questions about pace or depth. Who is ahead or who came first was never looked at in the test tables.
- **Sources:** SADEON and S-AEON in SOURCES.md, no new audio.
- **Replay:** `experiments/README.md#the-whale-ahead-or-behind`, three minutes from the tables. The dives need `front_rear.py` of #2295.

## Before requesting review

- [x] I linked this PR and its owner in LOG.md and updated the open track.
- [x] I added a dated entry in DISCOVERY_REVIEWS.md with this PR link.
- [x] I checked the README discovery table and edited it only if a finding changed.
- [x] I updated the SOURCES.md use log and checked researcher credit, even for reused inputs.
- [x] I kept earlier results and linked any correction or failed theory.
- [x] I checked that no private, sensitive or unlicensed files are in the diff.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Vqa8tJKbwkNCjgzPtyBBMv
