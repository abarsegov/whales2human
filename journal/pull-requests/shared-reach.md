<!-- Title: [NEW] Hunting whales 3 km apart are as alike as close neighbours, but not whales at two stations 85 km apart or more (three frozen tests) -->
Builds on #2097 and contains its commits. Please review that one first.

## One claim

- **ID:** NEW. Parents: T-2097, T-1254, T-1978.
- **Owner:** @abarsegov.
- **Agent:** Claude Code made the rules on 2018-2019, froze them, scored two other seasons once and tried to break the result. No second person has checked it.
- **Type:** three planned tests. The seasons of the first two had been used before for other questions. The likeness had never been sorted by distance in them. The whales of the third had never been tracked.
- **After this PR a reader should believe:** at one site, whales 3 km apart or more are alike in course and in click pace, and closer whales are not shown to be more alike. So what they share is not a matter of close company. In click pace it does not reach the next station, 97 km away or more off the coast and 85 km or more in the Gulf of Maine, so it is no rhythm of the whole coast or of one sea basin either.

It adds one row to the README table. The progress bar is unchanged.

## Evidence

- **Plans:** `experiments/moves-together/reach-plan.md`, commit 46ad075bb, `wide-plan.md`, commit d15af84c3, and `gulf-wide-plan.md`, commit da8ddd548. Each was committed before its score.
- **Data:** whale tracks with distances from ADEON seafloor landers, nearly all at Blake Escarpment.

| 97.5% intervals, 2017-2018 and 2019-2020 | Closer than 1.5 km | 3 km apart or more | Near less far |
| --- | --- | --- | --- |
| Course | +0.47 (+0.18 to +0.74), 199 pairs | **+0.96 (+0.24 to +1.76)**, 214 pairs | -0.50 (-1.32 to +0.26) |
| Click pace | +0.36 (+0.15 to +0.67), 323 pairs | **+0.41 (+0.15 to +0.92)**, 419 pairs | -0.05 (-0.46 to +0.25) |

Whales of other days at the same distances: -0.04 to +0.01.

**Second test, click pace, whales of different recordings up to 12 hours apart, seven stations, 95% intervals**

| Same station | Another station, 97 km away or more | Difference |
| --- | --- | --- |
| +0.31 (+0.22 to +0.43) | +0.02 (-0.07 to +0.12) | **+0.28 (+0.18 to +0.42)** |

One whale can be heard twice at one station but not at two. With two whales of one recording instead, so two for certain, it is +0.41 (+0.30 to +0.54) against +0.05 (-0.12 to +0.18). It also stands in each season and without any one station. A weak rhythm of the whole coast stays possible: planted with 30% of the spread it is found in 68% of runs, with 10% in 10%.

**Third test, the same inside the Gulf of Maine, 1,505 new whales, stations 85 km apart or more**

| One recording | Another station, up to 12 hours | Difference |
| --- | --- | --- |
| +0.41 (+0.21 to +0.63) | +0.03 (-0.03 to +0.10), 17,500 pairs | **+0.38 (+0.18 to +0.58)** |

A rhythm of the whole Gulf that carried 20% of the spread would have been seen in 98% of planted runs, 10% in 70%.

- **Could it see closeness?** For pace yes: a likeness planted in close whales only gives near less far +0.45 (+0.14 to +0.82). For course hardly.
- **Tried to break it:** ranges a third too long, every station-day left out, far pairs 60 degrees apart or more. Pace stands in all three. For course the first leaves only 49 pairs and is open.
- **Counterexample:** at two shallow sites without distances, whales 60 degrees away added nothing to a forecast.
- **Also in this PR:** the shared depth of T-1257 against whales of other days at the same places. The place does not explain it in two seasons (+0.25, +0.38). In 2019-2020 nothing certain is left (+0.03, -0.16 to +0.34), as the page already warned.
- **Weakest points:** one site for the first test. Nothing is known between 5 and 85 km. One big group and one patch of prey look the same here. No contact is shown or ruled out.
- **What would refute it:** another site with distances where whales 3 km apart are no more alike than whales of other days.
- **Sources:** SADEON and S-AEONP in SOURCES.md. The third test uses five AEON recorders read for it, 331 recordings pinned by SHA-256.
- **Replay:** `experiments/README.md#how-far-apart-whales-are-still-alike`, three minutes from the tables. No manual step.

## Before requesting review

- [x] I linked this PR and its owner in LOG.md and updated the open track.
- [x] I added a dated entry in DISCOVERY_REVIEWS.md with this PR link.
- [x] I checked the README discovery table and edited it only if a finding changed.
- [x] I updated the SOURCES.md use log and checked researcher credit, even for reused inputs.
- [x] I kept earlier results and linked any correction or failed theory.
- [x] I checked that no private, sensitive or unlicensed files are in the diff.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Vqa8tJKbwkNCjgzPtyBBMv
