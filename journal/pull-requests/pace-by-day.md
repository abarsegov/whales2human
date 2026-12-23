<!-- Title: [T-2273] Hunting whales click faster by day in two regions, and that is not why whales of one hour click alike (frozen test) -->
Builds on #2233, which builds on #2022, and contains their commits. Please review those first.

## One claim

- **ID:** T-2273. Parents: T-1978, T-2022.
- **Owner:** @abarsegov.
- **Agent:** Claude Code found the pattern in one year, froze the test, scored it once and tried to break it. No second person has checked it.
- **Type:** planned test. The paces had been used before for other questions, never by the hour of the day.
- **After this PR a reader should believe:** at the entrance of the Gulf of Maine and off Virginia to Florida hunting sperm whales leave less time between clicks by day than in the evening. This explains little of why two whales of the same hour click alike.

It adds one row to the README table. The progress bar is unchanged.

## Evidence

- **Plan:** `experiments/daylight/plan.md`, commit 94629d5b5.

| Interval between clicks, 6 to 15 hours against 18 to 24 hours solar time | Difference | We expected | |
| --- | --- | --- | --- |
| **Entrance of the Gulf of Maine, 2023 to 2025, main test**, 1,876 whales | **-9% (-13 to -4)** | held | **held** |
| Inside the Gulf of Maine, nine recorders | -4% (-12 to +5) | held | not confirmed |
| Off Virginia to Florida, 5,003 whales | **-4% (-6 to -2)** | not held | **held** |
| Pacific, off California and Mexico | +14% (-5 to +33) | do not know | not confirmed |

95% for the main test, 98.33% for the others, whole weeks drawn.

- **What it means for the goal:** if the clock set the pace of all, one whale would foretell another without either knowing. But the hour of the day foretells only 1 to 3% of the differences, and without it two whales of one recording are nearly as alike as before, +0.16 against +0.18.
- **Strongest rival:** noise with a daily rhythm hides faint whales. Off the coast the difference is the same in each third of the noise. At the entrance it is -5% (-12 to +3) in the quietest third and -12% in the noisiest, so noise may add to it there.
- **Other checks:** faint and loud whales, lone whales and company, only intervals below 0.8 s, every day counted once.
- **Counterexample:** Hatteras, Jacksonville, Savannah Deep and the Virginia Canyons show nothing.
- **A second planned test failed:** whales at Blake Escarpment hunt 106 m deeper by day (explored). At two other places it is +2 m (-93 to +50), with 29 whales by day.
- **Weakest points:** a recorder knows no individuals, so whales that change their pace and others that take their place look the same. The cause is unknown.
- **What would refute it:** two more years at the entrance of the Gulf without a difference, or tagged whales that keep their pace through day and night.
- **Sources:** S-AEONP, SADEON, S285P and S279A in SOURCES.md. No new audio read.
- **Replay:** `experiments/README.md#click-pace-by-day`, three minutes from the tables. No manual step.

## Before requesting review

- [x] I linked this PR and its owner in LOG.md and updated the open track.
- [x] I added a dated entry in DISCOVERY_REVIEWS.md with this PR link.
- [x] I checked the README discovery table and edited it only if a finding changed.
- [x] I updated the SOURCES.md use log and checked researcher credit, even for reused inputs.
- [x] I kept earlier results and linked any correction or failed theory.
- [x] I checked that no private, sensitive or unlicensed files are in the diff.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Vqa8tJKbwkNCjgzPtyBBMv
