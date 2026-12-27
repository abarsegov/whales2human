<!-- Title: [T-2273] Hunting whales click faster by day at the entrance of the Gulf of Maine and at Blake Escarpment, and a daily curve explains little of why whales of one hour click alike (frozen test) -->
Builds on #2233, merged.

## One claim

- **ID:** T-2273. Parents: T-1978, T-2022.
- **Owner:** @abarsegov.
- **Agent:** Claude Code found the pattern in one year, froze the test, scored it once and tried to break it. @siriusfreak recomputed both tests with an own program, same numbers and verdicts.
- **Type:** planned test. The paces had been used before for other questions, never by the hour of the day.
- **After this PR a reader should believe:** at the entrance of the Gulf of Maine and at Blake Escarpment hunting sperm whales leave less time between clicks by day than in the evening. The planned test off Virginia to Florida held as a whole, but without Blake Escarpment -1.4% (-5 to +2) is left, and four other places there show nothing. A daily curve explains little of why two whales of the same hour click alike.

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

- **What it means for the goal:** if the clock set the pace of all, one whale would foretell another without either knowing. A daily curve for each place, fitted after the score, foretells only 1 to 3% of the differences. Without it two whales heard together for two minutes stay at +0.22 against +0.23 at the entrance (change -0.01, -0.07 to +0.04) and +0.15 against +0.16 off the coast (-0.01, -0.04 to +0.02). So up to a third could still be the hour at the entrance. The planned form, with the curve of 2022 for all places, takes nothing away (+0.18 to +0.18, +0.16 to +0.29), but that curve does not fit the coast.
- **Strongest rival:** noise with a daily rhythm hides faint whales. Off the coast the difference is the same in each third of the noise. At the entrance it is -5% (-12 to +3) in the quietest third and -12% in the noisiest, so noise may add to it there.
- **Added on 27 December:** slow callers near the sea floor of Virginia Canyons, likely no whales ([#3654](https://github.com/DenisSergeevitch/whales2human/pull/3654) by @codeproger), call mostly by night. Without them the coast stays at -4% (-6 to -2), but -1% (-4 to +2) if every day counts once.
- **Other checks:** faint and loud whales, lone whales and company, only intervals below 0.8 s, every day counted once.
- **Counterexample:** Hatteras, Jacksonville, Savannah Deep and the Virginia Canyons show nothing.
- **A second planned test failed:** whales at Blake Escarpment hunt 106 m deeper by day (explored). At two other places it is +2 m (-93 to +50), with 29 whales by day.
- **Weakest points:** a recorder knows no individuals, so whales that change their pace and others that take their place look the same. The cause is unknown.
- **What would refute it:** two more years at the entrance of the Gulf without a difference, or tagged whales that keep their pace through day and night.
- **Sources:** S-AEON, SADEON, S285P and S279A in SOURCES.md. No new audio read.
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
