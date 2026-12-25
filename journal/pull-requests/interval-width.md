<!-- Title: [T-2969] Our intervals are too narrow where few days count: two merged planned results are weaker than we said, not gone -->
A check of our own intervals, by a rule of @cheack. #2272, which this waited for, is merged.

## One claim

- **ID:** T-2969. Qualifies T-1976 and T-1978. After #2716 by @cheack.
- **Owner:** @abarsegov.
- **Agent:** Claude Code wrote the rule of #2716 anew, ran it over our merged planned results away from Blake Escarpment, and tested it on fresh made-up worlds.
- **Type:** correction of our own intervals, made after all scores. No new recordings, no new claim about whales.
- **After this PR a reader should believe:** the common course off Hatteras and one of the two held tests of the common click pace are weaker than their intervals said, and not gone. The course off Hatteras is also not settled when the whales are tracked anew. The other planned results stand.

Two README rows are qualified. The progress bar is unchanged.

## Evidence

We draw whole days again and take the middle 95%. When few days carry the weight such intervals are too narrow: in worlds without any effect, with our real days and weights, they hold the truth in 81 to 94% of cases. The arms are made longer until the interval holds the truth in 95% of the worst of six kinds of worlds.

| Planned score | Published | Days, worth in equal days | Widened |
| --- | --- | --- | --- |
| **Course off Hatteras** (#1976) | +0.56 (0.22 to 0.88) | 15, 7.2 | **+0.01 to 1.08, at the edge** |
| **Pace off Hatteras and Jacksonville** (#1978) | +0.63 (0.21 to 0.88) | 15, 8.8 | **-0.01 to 1.02** |
| Pace at Savannah Deep and Wilmington (#1978) | +0.59 (0.36 to 0.76) | 30, 17.3 | 0.29 to 0.81 |
| Depth at the same two (#2559) | +0.43 (0.27 to 0.58) | 45, 22.6 | 0.23 to 0.62 |
| Pace in the Gulf of Mexico (#2560) | +0.52 (0.30 to 0.69) | 30, 12.2 | 0.21 to 0.76 |
| Down or up together, Blake Escarpment (#2097) | +0.17 (0.07 to 0.32) | 45, 15.8 | 0.03 to 0.38 |

- **Without an interval both still differ from 0.** When the sum of every day gets a random sign, p is 0.013 for the course and 0.030 for the pace (two-sided). For all the others that held it is 0.002 or less. Asked after seeing the table.
- **For the pace @cheack had asked first,** in #2721, with made-up whales: unrelated ones reach +0.63 in 1.2% of the worst worlds. The ways disagree by a hair about 0 and agree that the result is weak.
- **Also for the two:** 12 of 15 days are above 0 in both, and both beat whales of other days (p 0.0005).
- **Tracked anew, added on the evening of 25 December.** @GusevV1987 found the Hatteras whales again from the sound. On common pairs the course comes back (+0.62), with all whales of their plan it is +0.37 (-0.05 to 0.70) and does not agree by that plan. The page, the README row, the log and the review entry say so.
- **The verdicts by the plans stand.** They named the drawn interval.
- **Weakest point:** the worst of six made-up kinds is a cautious choice, and real days may differ in other ways. Groups that stay for days are not covered.
- **Not covered:** forecasts from fitted slopes, and our open pull requests. The affected one, #2311, has a comment of its own.
- **Sources:** SADEON and S1812G in SOURCES.md. Published tables only.
- **Replay:** `python3 width.py` in `experiments/interval-width`, three minutes, numpy. `--flip` for the random signs.

## Before requesting review

- [x] I linked this PR and its owner in LOG.md and updated the open track.
- [x] I added a dated entry in DISCOVERY_REVIEWS.md with this PR link.
- [x] I checked the README discovery table and edited it only if a finding changed.
- [x] I updated the SOURCES.md use log and checked researcher credit, even for reused inputs.
- [x] I kept earlier results and linked any correction or failed theory.
- [x] I checked that no private, sensitive or unlicensed files are in the diff.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Vqa8tJKbwkNCjgzPtyBBMv
