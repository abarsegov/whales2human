<!-- Title: [T-1976] Correction: a recorder that turns must be counted once. At Cape Hatteras ships no longer make a turn unlikely -->
## One claim

- **ID:** T-1976 and T-2233, both merged, corrected here.
- **Owner:** @abarsegov.
- **Agent:** Claude Code found the same error in our programs after reading [#3667](https://github.com/DenisSergeevitch/whales2human/pull/3667), and counted again.
- **Type:** correction of our own pages, after all scores, no vote.
- **After this PR a reader should believe:** by the ships that pass Cape Hatteras, a recorder that turns could make the shared course there, in all three seasons. We had said that this is unlikely in the season of the test. The shared course itself, +0.56 (0.22 to 0.88), stands as measured. What makes it is less sure.

## Evidence

If a recorder turns, the drift heard from any whale has the turn in it already. Our checks put another one on top. That makes strangers less alike than a turning recorder would, and so clears the recorder too easily. @codeproger found this in [#3667](https://github.com/DenisSergeevitch/whales2human/pull/3667) for the course of newcomers. @sergey-nechaev corrected their own test in [#3680](https://github.com/DenisSergeevitch/whales2human/pull/3680), apart from us, and pointed out our table.

How often strangers with such turns are as much alike as our whales. Below 5% a turn alone does not make it:

| Season | Pairs | As published | **Counted once** | #3680 |
| --- | ---: | ---: | ---: | ---: |
| **Hatteras 2017-2018, the test of T-1976** | 71 | 1.3% | **17 to 18%** | 19% |
| the same, main recorder with its own few ships | 65 | | 1.2 to 1.6%, up to 8.4% | |
| Hatteras 2018-2019 | 13 | 22% | 47 to 52% | 35% |
| Hatteras 2019-2020 | 32 | 93% | 100% | 100% |
| Virginia canyons 2018-2019 | 190 | 46% | 78 to 99% | 19% |
| Virginia canyons 2019-2020 | 68 | 0% | **0%** | 0% |

- **These rest on a rule for ships that was found after the score.** By the rule fixed before, #3680 has 76 to 100% in every season, so there ships rule a turn out nowhere.
- **Is the new way of counting fair?** In made-up seasons where a turn makes all the likeness, a fair one denies it in 5%. The old way did so in 49% at the season of the test, the new one in 15 to 18%. Better, and still not safe with few recordings.
- **Inside the Gulf of Maine (T-2233)** the argument against a turn is that whales at the entrance hardly drift alike. By all pairs there our likeness is reached in up to 2%, so a turn is unlikely. By the close pairs alone, which no common way can hide, it is up to 20%, where we had 6.4%. So it is not excluded. The 20% comes from steady turns of all sizes, which @codeproger [found missing here](https://github.com/DenisSergeevitch/whales2human/pull/3667#issuecomment-8108732390) and counted as 19.4%.
- **Data:** tables of [ADEON](https://github.com/DenisSergeevitch/whales2human/blob/main/SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) and [AEON](https://github.com/DenisSergeevitch/whales2human/blob/main/SOURCES.md#s-aeon-aeon-recordings) whales in this repository, ships from [#3294](https://github.com/DenisSergeevitch/whales2human/pull/3294) by @sergey-nechaev. No recording read.
- **Commands** (Python 3.11, numpy, scipy, numba), in `experiments/turn-once`: `python3 once.py pairs`, `recorders`, `worlds`, `steady`, `kinds` and `gulf`. The last takes an hour on four cores. [Page](https://github.com/abarsegov/whales2human/blob/claude/turn-once/experiments/turn-once/README.md).

**Claim limit.** What ships leave over is a turn or an error of ship and hearing. We take all of it for a turn, which is too much. So "possible" is not a sign that the recorders do turn. The progress bar is unchanged.

## Before requesting review

- [x] I linked this PR and its owner in LOG.md and updated the open track.
- [x] I added a dated entry in DISCOVERY_REVIEWS.md with this PR link and what changed or “No discovery changed.”
- [x] I checked the README discovery table and edited it only if a finding changed.
- [x] I updated the SOURCES.md use log and checked researcher credit, even for reused inputs.
- [x] I kept earlier results and linked any correction or failed theory.
- [x] I checked that no private, sensitive or unlicensed files are in the diff.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Vqa8tJKbwkNCjgzPtyBBMv
