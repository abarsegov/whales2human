<!-- Title: [T-2150] Hunting whales 3 km apart click at a similar pace too (frozen test at one site). How far this reaches is open -->
Builds on #2097, #1978 and #2022, all merged. To make the tables with the right range again from the tracks #2272 is needed, which is open.

## One claim

- **ID:** T-2150. Parents: T-2097, T-1254, T-1978.
- **Owner:** @abarsegov.
- **Agent:** Claude Code made the rules on 2018-2019, froze them, scored two other seasons once and tried to break the result. @siriusfreak recounted the first two tests from the tables and got every number.
- **Type:** three planned tests. The seasons of the first two had been used before for other questions. The likeness had never been sorted by distance in them. The whales of the third had never been tracked.
- **After this PR a reader should believe:** at one site, whales 3 km apart or more click at a similar pace. Their course passed the same planned test on narrow ground: only whales 90 degrees apart or more show it, and without two days it is no longer certain. Whether closer whales are more alike is open. Most of the likeness is what the whole place has in common for an hour or two, which may be one group, common prey or the state of the water. How far it reaches is open: inside the Gulf of Maine no common pace is seen between stations 85 km apart or more, but whales heard together there are not shown to share one either. Off the coast a like test depends on how days are weighed.

**Changed after review:** the claim is narrower and leads with the pace, the numbers have the right range, the weight of a day is checked, and the range fault that @GusevV1987 found is corrected. No planned verdict of the first two tests changes.

**Corrected on 24 December, found by @DenisSergeevitch:** the second and third test took every two rows of one recording for two whales. One whale that pauses gives two rows. With whales heard at the same time the third test is **not confirmed**. The same label stood on the merged page of T-2135, and is corrected here too.

It adds one row to the README table. The progress bar is unchanged.

## Evidence

- **Plans:** `experiments/moves-together/reach-plan.md`, commit 46ad075bb, `wide-plan.md`, commit d15af84c3, and `gulf-wide-plan.md`, commit da8ddd548. Each was committed before its score.
- **Data:** whale tracks with distances from ADEON seafloor landers, nearly all at Blake Escarpment.

| 97.5% intervals, 2017-2018 and 2019-2020 | Closer than 1.5 km | 3 km apart or more | Near less far |
| --- | --- | --- | --- |
| Course | +0.48 (+0.18 to +0.77), 203 pairs | **+0.91 (+0.16 to +1.73)**, 210 pairs | -0.44 (-1.30 to +0.37) |
| Click pace | +0.35 (+0.15 to +0.62), 315 pairs | **+0.41 (+0.16 to +0.92)**, 425 pairs | -0.06 (-0.45 to +0.21) |

Whales of other days at the same distances: -0.04 to +0.01.

**Second test, click pace, whales of different recordings up to 12 hours apart, seven stations, 95% intervals**

| Same station | Another station, 97 km away or more | Difference |
| --- | --- | --- |
| +0.31 (+0.22 to +0.43) | +0.02 (-0.07 to +0.12) | **+0.28 (+0.18 to +0.42)** |

One whale can be heard twice at one station but not at two. With two whales heard at the same time instead, so two for certain, it is +0.33 (+0.23 to +0.45) against +0.05 (-0.12 to +0.18), difference +0.28 (+0.12 to +0.48). First given as +0.41, with pairs that may be one whale. It also stands in each season and without any one station. A weak rhythm of the whole coast stays possible: planted with 30% of the spread it is found in 68% of runs, with 10% in 10%.

**Third test, the same inside the Gulf of Maine, 1,505 new whales, stations 85 km apart or more**

| | One recording | Another station, up to 12 hours | Difference |
| --- | --- | --- | --- |
| As scored, every two rows | +0.41 (+0.21 to +0.63), 452 pairs | +0.03 (-0.03 to +0.10), 17,500 pairs | +0.38 (+0.18 to +0.58) |
| **Whales heard at the same time** | **+0.22 (-0.15 to +0.58)**, 208 pairs | the same | **+0.18 (-0.17 to +0.53), not confirmed** |

#2022 had scored the same whales with that rule and found the common pace inside the Gulf not confirmed. What stays: two stations never hold one whale at once. A rhythm of the whole Gulf that carried 20% of the spread would have been seen in 98% of planted runs, 10% in 70%.

- **As first scored, with the faulty range:** course +0.96 (+0.24 to +1.76), pace +0.41 (+0.15 to +0.92) for whales 3 km apart or more, near less far -0.50 (-1.32 to +0.26) and -0.05 (-0.46 to +0.25).
- **The course taken apart** (`limits.py`, 97.5%): 90 degrees apart or more +1.14 (+0.38 to +2.32), less than 90 degrees -0.86 (-2.86 to +0.16), without 11 September and 4 October 2018 +0.42 (-0.11 to +0.73).
- **Weight of a day.** It is root n in the frozen programs and was not named in the plans. In pace far whales are alike under every weight, in course the interval starts at zero if every day counts alike. If every pair counts alike, the second test falls to +0.05 (-0.02 to +0.21), so we no longer build on it. With certain pairs only it is 0.00 (-0.15 to +0.30).
- **Less the hour of the place:** pace +0.06 near and +0.05 far, course +0.10 near and -0.04 far.
- **Could it see closeness?** In pace, mostly: a likeness of 40% planted in close whales only is seen in 84% of 200 runs, near less far +0.35 on average (@DenisSergeevitch: +0.33, 75% of 60 runs; @siriusfreak: +0.32). In course hardly: 30%. The single planted run shown before, +0.45, was a lucky draw.
- **Tried to break it:** ranges a third too long, every station-day left out, far pairs 60 degrees apart or more. Pace stands in all three. For course the first leaves only 49 pairs and is open.
- **Counterexample:** at two shallow sites without distances, whales 60 degrees away added nothing to a forecast.
- **Also in this PR:** the shared depth of T-1257 against whales of other days at the same places. The place does not explain it in two seasons (+0.25, +0.38). In 2019-2020 nothing certain is left (+0.03, -0.16 to +0.34), as the page already warned.
- **Weakest points:** one site for the first test. Two days carry 62% of the course of far whales. That course shows only across the recorder, 90 degrees apart or more. Nothing is known between 5 and 85 km. One big group and one patch of prey look the same here. No contact is shown or ruled out.
- **What would refute it:** another site with distances where whales 3 km apart are no more alike than whales of other days.
- **Sources:** SADEON and S-AEON in SOURCES.md. The third test uses five AEON recorders read for it, 331 recordings pinned by SHA-256.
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
