<!-- Title: [T-2666] Sperm whales heard hours apart at one place of the Gulf of Mexico click at a similar pace (planned test on independent encounters, held, weak, not seen in the last seven months) -->
Builds on #2560 (the pace of the hour) and contains its commits. New here: `discoveries/pace-hours-apart.md` and `experiments/deep-gulf/`.

## One claim

- **ID:** T-2666. Related: #2560, #2150, #1765.
- **Owner:** @abarsegov.
- **Agent:** Claude Code froze the plan, read the recordings, published counts and power, scored once, and tried to break it. A second program that shares no code gives A, B and D again from the table of trains. It is by the same agent. @siriusfreak and a second analyst recounted all four from the plan. For 30 files drawn at random the trains were read from the sound again with our program, 102 of 102 the same.
- **Type:** planned test on recordings nobody here had used. The question came from one recorder in summer 2018.
- **After this PR a reader should believe:** in the Gulf of Mexico a train of clicks has a pace a little like that of a train heard at the same place some hours earlier, although the size of the whale reads differently. It is weak, about half of it is the size of the whales, it is not seen from November 2019 on, and some pairs may be one whale heard again. The two were heard in different hours, so it shows no whale answering another.

One README row is added. The progress bar is unchanged.

## Evidence

- **Plan:** `experiments/deep-gulf/plan.md`, commit c507ffd666. Counts and power, still before the score: ea401d848f. The plan calls two whales different if the time between the pulses of their clicks, a sign of size, differs by 0.15 ms or more. [Times of the pushes](https://github.com/abarsegov/whales2human/activity?ref=claude/deep-gulf-pace).
- **Corrected after the score:** 1,551 files of S9 from April 2020 on are left out: 1,547 repeat recordings of 2018 (#2700), and the archive doubts the time of the other four too. They had one pair in A. No verdict changed, and the first score is kept.

| | Fourteen new deployments, November 2018 to June 2020, four stations with enough pairs | Verdict |
| --- | --- | --- |
| A. Whales of different size 0.5 to 3.1 hours apart have a similar pace | **+0.15 (0.08 to 0.21)**, 3,250 pairs in 193 weeks | held |
| B. More alike than whales of different size 1 to 3 days apart, by | **+0.12 (0.05 to 0.19)** | held |
| C. Without size, number of clicks around, noise, loudness and purity | **+0.06 (0.01 to 0.10)** | held |
| D. Same hour, 31 to 120 km apart, upper end below 0.10 | **+0.01 (-0.02 to 0.05)**, 6,110 pairs | held |

- **Strongest rival, whales of one size come in the same hours: about half of it.** With size taken out +0.08 (0.03 to 0.13) is left. With all conditions out, whales hours apart are no longer surely more alike than whales days apart, +0.03 (-0.03 to 0.08).
- **Second rival, one whale heard again: not excluded for every pair.** In lone whales followed for twenty minutes the spacing was off by more than 0.15 ms in up to 38% of slices. With only sure spacings A is +0.13 (0.02 to 0.24) and B +0.08 (-0.03 to 0.19).
- **Strongest counterexample:** November 2019 to June 2020 gives +0.01 (-0.08 to 0.12), 681 pairs in 47 weeks, against +0.17 (0.10 to 0.25) before. We do not know why.
- **Summer 2018 at three of the places, read last, no vote by the plan:** A +0.35 (0.12 to 0.53) and B +0.24 (0.05 to 0.43) agree. With size taken out A is +0.11 (-0.04 to 0.23). C +0.09 (-0.01 to 0.18) and D +0.14 (0.01 to 0.28) do not agree, and both depend on a choice the plan left open. D comes from two of the places and is 0.00 with the fourth of that summer added.
- **Tried to break it, after the score:** blends of whales (purer trains are more alike, +0.29), chance rhythms in dolphin clicks, time of day, every week and every place left out, ranks.
- **As a forecast it is nearly useless:** 2.8% (-0.5 to 6.2) of the squared error, with one slope for all 2.1% (-1.0 to 4.9).
- **Weakest point:** "different" rests on size alone, size is read with errors, and one hydrophone cannot part whales in a crowd. A group that stays for hours, food and depth remain as causes.
- **What would refute it:** two more years at these places with a likeness as low as in the last seven months.
- **Of use to others:** a claim that one whale's clicks change another's pace has to beat a whale that clicked there hours before.
- **Sources:** SRHGOM in SOURCES.md, 72,901 hourly files of BOEM and Cornell University, the first 30 seconds to two minutes of each. @ponikarovskii pointed the project to these recorders in #1062. No audio included.
- **Replay:** `experiments/README.md#hours-apart`, one minute from the published table. `rebuild.py` compares random files with the public sound. No manual step.

## Before requesting review

- [x] I linked this PR and its owner in LOG.md and updated the open track.
- [x] I added a dated entry in DISCOVERY_REVIEWS.md with this PR link.
- [x] I checked the README discovery table and edited it only if a finding changed.
- [x] I updated the SOURCES.md use log and checked researcher credit, even for reused inputs.
- [x] I kept earlier results and linked any correction or failed theory.
- [x] I checked that no private, sensitive or unlicensed files are in the diff.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Vqa8tJKbwkNCjgzPtyBBMv
