<!-- Title: [T-2560] In the Gulf of Mexico whales heard at once share a click pace (planned test, held on new hours, not on independent encounters) -->
Stands alone. It takes the shared click pace of #1978, #1979 and #2022 to a fourth region and for the first time through whole hunts.

## One claim

- **ID:** T-2560. Related: #1978, #2022, #2310.
- **Owner:** @abarsegov.
- **Agent:** Claude Code froze four plans, counted the whales, showed the power, scored each plan once, and tried to break it. A second program that shares no code gives the same numbers. @siriusfreak rebuilt them once more from the published tables. Detection and tracks have not been rebuilt from the sound.
- **Type:** planned test on new hours of a known season. The comparison of a whale with itself was found after the score.
- **After this PR a reader should believe:** in the Gulf of Mexico whales that hunt at the same time click at a similar pace. This held on new hours of the same season and not on independent encounters. A planned forecast from the others' pace held by its rule, but only because of days that had shaped the question, so nobody should rely on it. No listening is shown.

One README row is added. The progress bar is unchanged.

## Evidence

- **Plans:** `experiments/gulf-pace/plan.md`, commit 92ca10918c, and `plan-more.md`, commit 5580e92d64.

| | New hours, planned | Verdict |
| --- | --- | --- |
| Whales heard at once click at a similar pace | **+0.52 (0.30 to 0.69)**, 1,598 pairs on 30 days | held |
| They do not take up each other's changes within five minutes | +0.09 (-0.02 to 0.19), limit 0.15 | not confirmed |
| Others foretell a whale's pace 15 minutes ahead beside its own past | +0.30 (0.06 to 0.44), 7.5% of the squared error. On the 8 days without a pair in the first files +0.07 (-0.23 to 0.25) | held by its rule, not relied on |
| C without 17 September 2018, asked in review | +0.23 (0.00 to 0.38), 3.6% of the squared error | no vote |
| The first plan, season of 2019 to 2020 only | 5 days with two whales at once, 15 needed | no verdict |

- **After the score:** ten minutes ahead a companion's present pace gives +0.48 (0.18 to 0.68), the whale's own +0.44 (0.13 to 0.67). Difference -0.04 (-0.12 to 0.05), 140 whales on 19 days. Up to eight minutes ahead its own is somewhat better, by 0.10 (0.03 to 0.23) after five.
- **Strongest rival, a shared hour: a possible explanation.** Whales that had fallen silent before this one was heard foretell as well, +0.59 (0.18 to 0.78). Whales that hunt one after the other are as alike as whales heard at once for about an hour. One of five drawings with a pace of the hour and nobody minding another gives the same forecast, the others give less.
- **The clock does not set it.** A third plan, `plan-day.md`, commit 0824d23ac9, asked whether these whales click faster by day, as in two other regions (#2273). Not confirmed: -2% (-5 to 0). Without a curve of the day whales heard at once are as alike as before.
- **Nor do ships or air guns.** A fourth plan, `plan-sound.md`, commit f623619f1d, frozen before the low sound of the test hours was read. With that sound taken out the likeness of whales heard at once does not fall (-0.03, -0.07 to 0.01, of +0.52). The interval between clicks is the same with regular air-gun pulses, 0% (-6 to 10). The first files had hinted at -10%. What sets the hour stays open.
- **A filter against dolphins that no plan named** (@solucas1 asked): clicks louder at 4 to 4.7 kHz than at 2 to 3 kHz are dropped. Without it A is +0.80 and C +0.29, but about half of the added tracks are chance rhythms in dolphin clicks. With the filter and only tracks with even clicks A is +0.48 (0.22 to 0.68) and C +0.30 (0.02 to 0.44).
- **Tried to break it:** whales swapped where their angles cross, echoes, clicks lost in noise, the heaviest days, odd paces.
- **Weakest point:** new hours are not new encounters. The files lie between those that shaped the question, partly with the same groups on the same days: 17 of 30 days, 59% of the weight. The independent days are 12, too few for a vote. One day carries half of the forecast, and on the 8 days without a pair in the first files it is +0.07 (-0.23 to 0.25).
- **Another sea, exploratory:** off Blake Escarpment a whale ten minutes later is like itself (+0.62) and hardly like a companion (+0.16). The gap differs from that in the Gulf of Mexico by 0.43 (0.03 to 0.90), 45 whales on 7 days only.
- **Not shown:** that a whale attends to another. Why large males at the entrance of the Gulf of Maine keep a pace of their own (#2310) and these whales do not.
- **What would refute it:** a season with 15 days or more in which a whale's own pace ten minutes before is closer to its next one than a companion's by 0.2 or more, bounds above 0.
- **Sources:** S1812G in SOURCES.md, 2,787 files of three deployments, size and MD5 of each listed. @ponikarovskii pointed the project to these arrays in #1062.
- **Replay:** `experiments/README.md#the-pace-of-the-hour`, two minutes from the published tables. Run again from a clean copy of the branch, every output was the same. No manual step.

## Before requesting review

- [x] I linked this PR and its owner in LOG.md and updated the open track.
- [x] I added a dated entry in DISCOVERY_REVIEWS.md with this PR link.
- [x] I checked the README discovery table and edited it only if a finding changed.
- [x] I updated the SOURCES.md use log and checked researcher credit, even for reused inputs.
- [x] I kept earlier results and linked any correction or failed theory.
- [x] I checked that no private, sensitive or unlicensed files are in the diff.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Vqa8tJKbwkNCjgzPtyBBMv
