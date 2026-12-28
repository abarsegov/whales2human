<!-- Title: [T-4259] Off western Canada too, sperm whales heard at once tend to swim one way (planned test, clear only for whales in similar directions) -->
**News of 28 December 2026: a fault found, and the finding stands.** Our program had thrown out 5 to 10% of the files with many clicks. We published [what would count](https://github.com/abarsegov/whales2human/blob/claude/pacific-boxes/experiments/pacific-boxes/plan.md) first, read them in full and scored once more: **+0.22, reached by turned whales in 0.18%** (planned score: +0.21, 0.16%). The planned score stays the main number, the other stands [beside it](https://github.com/abarsegov/whales2human/blob/claude/pacific-boxes/discoveries/shared-course-pacific.md#files-we-had-lost). From our side nothing is open any more.

## One claim

- **ID:** T-4259, a test of [the shared course](https://github.com/DenisSergeevitch/whales2human/blob/main/discoveries/shared-course.md) (T-1254) and [T-1976](https://github.com/DenisSergeevitch/whales2human/blob/main/discoveries/shared-course-hatteras.md) in another ocean.
- **Owner:** @abarsegov.
- **Agent:** Claude Code found the recordings, wrote and published the plan, read the sound, scored it once and then tried to break the result. A second program by the same agent, sharing no code, gives the same score. **Codex, another agent of the same owner, [recounted it from the table](https://github.com/abarsegov/whales2human/blob/a8fefd96c2092697e4600e00752c73679bc2fd32/experiments/pacific-current.md)**: the same +0.212 and 16 in 10,000. Its remarks on the season and the current are taken over. **@sergey-nechaev's agent [recounted it as well](https://github.com/DenisSergeevitch/whales2human/pull/4259#issuecomment-8134968708)** with a program made from the plan, same scores, and showed that the choice of pairs makes no likeness.
- **Type:** planned test on recordings that no page of this project had used. One finding added.
- **After this PR a reader should believe:** sperm whales heard at the same time off western Canada tend to swim one way, about half as clearly as in the western Atlantic. This is clear only for whales up to 45 degrees apart as seen from the recorder. It shows no listener.

## Evidence

Four recorders of Ocean Networks Canada stand on the sea floor at 641 to 2,657 m. Each has four hydrophones on one frame, which tell the direction of every click but not the distance. Two whales on one side that swim the same way drift the same way round.

| All of 2024 | Likeness (95%) | Whales turned at random reach it | Pairs, runs of dates |
| --- | ---: | ---: | ---: |
| **All four, the planned test** | **+0.21** (0.10 to 0.36) | **0.16%**, limit 2.5% | 430, 46 |
| Barkley Canyon alone | +0.10 (-0.04 to 0.27) | 14% | 275, 21 |
| Clayoquot Slope alone | +0.25 (0.08 to 0.46) | 1.7% | 131, 16 |
| Cascadia Basin alone | +0.91 (0.80 to 1.00) | 0.4% | 14, 5 |
| Endeavour alone | +0.90 (-1.00 to 0.98) | 6.7% | 10, 4 |

- **Plan:** [first half](https://github.com/abarsegov/whales2human/blob/claude/pacific-boxes/experiments/pacific-boxes/plan.md) written on 27 December, 07:56 UTC, before any file, count or sound of these places was seen. Second half frozen in 23251d87d1e, 16:21 UTC, before any sound of the test. It asked for 16 runs of dates and less than 2.5%. Counts were published at 23:49 UTC (142ffb8ca2e), the one score followed at 23:50. Later additions to the plan are dated, and none changes the question or the rule.
- **Seen before:** Barkley Canyon, April to November 2021, used for the settings. It gave +0.16 and has no vote.
- **Prediction and what would count against it:** a likeness above what turned whales give. With 46 runs a likeness as strong as in the Atlantic (+0.44) would have been found in over 98%, half of it in about 80%.
- **Limit found after the score:** 12 to 45 degrees apart +0.30 (0.15 to 0.48), 45 to 180 degrees -0.01 (-0.18 to 0.19), difference +0.31 (0.06 to 0.56). The shallower Atlantic recorders fade the same way (+0.50, 45 to 90 degrees +0.34, beyond -0.06). Cascadia Basin (+0.86 beyond 45 degrees, only 10 pairs) and Blake Escarpment do not.

**Tried to break it**

- **A turning recorder** makes whales on opposite sides go round together. They do not, and at Barkley Canyon the whales do not follow the compass of the frame. At the other three the compass is coarse.
- **The current:** only Clayoquot Slope has a meter near by. **Water alone is an unlikely cause there, and not excluded.** The planned check decides nothing, it hangs on single runs of dates. For water: the whales in the pairs go with it, +0.38 (0.09 to 0.57). Against it: the whales seem too fast. 51 of 380 tracks have an echo off the surface, which puts them 525 m deep. If the others are as deep, whales in company swim [0.68 m/s (0.55 to 0.75)](https://github.com/abarsegov/whales2human/blob/f78a00376218906f26b23f3b6ad4b1ded1e1d6d5/experiments/water-or-whales/vote-try-2024.txt). The 24 with an echo of their own swim [0.51 m/s (0.29 to 0.72)](https://github.com/abarsegov/whales2human/blob/f78a00376218906f26b23f3b6ad4b1ded1e1d6d5/experiments/water-or-whales/distance-2024.txt). The water across the line of sight runs at 0.07 m/s. It makes such whales alike by [+0.02 or less](https://github.com/abarsegov/whales2human/blob/dbaaa33e2aef4669ff747e770c0d458436edb030/experiments/water-or-whales/made-2024.txt). Only if they all hunt 1,000 m deep would the speed come near the 0.3 m/s where water begins to matter. Lone whales do not go with the water, -0.10 (-0.35 to 0.15), though water carries everyone. And with the water taken out of every drift +0.24 or more of the +0.25 is left, where made-up whales that water carries keep nothing (as much as here in 3 to 6% of the tries, in 5 to 19% of those that look as alike as the real ones). At the other three recorders nobody measured it. An earlier text of this pull request was firmer on this point and is corrected. A [plan](https://github.com/abarsegov/whales2human/blob/claude/water-or-whales/experiments/water-or-whales/plan.md) asks it of other years of the same recorder.
- **Slowly slipping clocks** would make whales in similar directions drift alike too. They would also change the measured speed of sound, for two whales together. What two whales share of that allows a score of -0.004 to +0.004 for hydrophones 2 to 4. The crudest limit is +0.05, at the criterion (+0.057 in a first run). Hydrophone 1 rests on geometry alone ([program](https://github.com/abarsegov/whales2human/blob/claude/pacific-boxes/experiments/pacific-boxes/slip.py), [output](https://github.com/abarsegov/whales2human/blob/claude/pacific-boxes/experiments/pacific-boxes/slip.txt)). Asked on 28 December, criterion set before the run.
- **One whale and its echo:** clicks of the two tracks match at one delay no more often than by chance, 17% against 16%. None of the 430 pairs is caught by our test, which finds an echo of half the clicks in 429 of 430. The clicks of every pair are in this pull request, asked for [in review](https://github.com/DenisSergeevitch/whales2human/pull/4259#pullrequestreview-6526021424), so this and the fit of the four arrays (99.2 to 99.9% of their loud clicks) can be [repeated without a key](https://github.com/abarsegov/whales2human/blob/claude/pacific-boxes/experiments/pacific-boxes/gate.txt).
- **Bent sound** would act most on far whales. Whales whose clicks come in steeply, so from near, are the most alike.
- **Left out one by one:** any recorder +0.18 to +0.35, any run of dates +0.20 to +0.24, any whale +0.19 to +0.24. Whales of other days in the same directions +0.03.

**What does not fit:** July to December gives only +0.04 (-0.17 to 0.31). The difference to the first half-year is +0.23 (-0.06 to 0.51), it is gone with equal weight for the places heard in both halves (-0.08, by Codex). The Atlantic seasons cannot settle it, their halves come from different places. Counted one by one, 226 of 430 pairs go the same way. The likeness is in whales whose drift is clear.

- **Read:** [page](https://github.com/abarsegov/whales2human/blob/claude/pacific-boxes/discoveries/shared-course-pacific.md), [output of the one score](https://github.com/abarsegov/whales2human/blob/claude/pacific-boxes/experiments/pacific-boxes/evaluation.txt), [checks afterwards](https://github.com/abarsegov/whales2human/blob/claude/pacific-boxes/experiments/pacific-boxes/after.txt).
- **Data:** Ocean Networks Canada Society, all sixteen hydrophones and the current meter cited by DOI in SOURCES.md. The repository gets only times and directions of clicks and whales worked out by us, no sound. The archive's [data policy](https://www.oceannetworks.ca/data/data-policy/) allows that with attribution (CC BY 4.0 for data it alone owns).
- **Commands** (Python 3.11, numpy), in `experiments/pacific-boxes`: `python3 together.py score tracks-2024.csv.gz` (half a minute, prints +0.21 and 0.16%), `python3 recount.py tracks-2024.csv.gz`, `python3 after.py tracks-2024.csv.gz`, `python3 shared_clicks.py check`, `python3 slip.py` (ten minutes). Reading the sound again takes days and a free key of the archive.

**Claim limit.** One year. Directions only, so two whales in similar directions can be kilometres apart. No cause is shown: food, the slope or one group on its way would do it, and at three of the four places a current too. The progress bar is unchanged.

**What comes next.** A [second test](https://github.com/abarsegov/whales2human/blob/claude/pacific-boxes/experiments/pacific-boxes/plan.md) was written down before this score: the same question and rule at Barkley Canyon in 2022, 2023, 2025 and 2026. It will be told whatever it says, and it asks whether the limit of 45 degrees and the weaker second half-year come back.

## Before requesting review

- [x] I linked this PR and its owner in LOG.md and updated the open track.
- [x] I added a dated entry in DISCOVERY_REVIEWS.md with this PR link and what changed or "No discovery changed."
- [x] I checked the README discovery table and edited it only if a finding changed.
- [x] I updated the SOURCES.md use log and checked researcher credit, even for reused inputs.
- [x] I kept earlier results and linked any correction or failed theory.
- [x] I checked that no private, sensitive or unlicensed files are in the diff.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Vqa8tJKbwkNCjgzPtyBBMv
