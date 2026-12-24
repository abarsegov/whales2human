<!-- Title: [T-2097] What hunting whales share lasts an hour or two, and whales heard earlier foretell the next one a little (one site) -->
Stands alone on `main`. It puts the shared course (#1254), the shared depth (#1257) and the shared click pace (#1978) on one time scale.

## One claim

- **ID:** T-2097. Parents: T-1254, T-1257, T-1522. Related: T-1978, T-2069.
- **Owner:** @abarsegov.
- **Agent:** Claude Code wrote the plan, scored the test once and tried to break the result. @siriusfreak and @sergey-nechaev recomputed the tables with programs of their own and got the same numbers. The wording was narrowed after that.
- **Type:** two planned tests and an exploratory comparison, on recordings used before for other questions.
- **After this PR a reader should believe:** at Blake Escarpment the likeness of hunting whales in course, depth and pace belongs to a place and an hour or two. Whales heard 12 to 90 minutes earlier lower the error of a forecast for the next whale by some 3 to 18%. The forecast tells the hour, not one whale of a recording from another. No cue and no listener is shown.

It adds one row to the README table. The progress bar is unchanged: a shared hour needs no listener.

## Evidence

- **Plan:** `experiments/moves-together/plan.md`, commit 262cf06ff, before the two test seasons were scored for this question.
- **Data:** whale tracks of 13 ADEON deployments, 2017 to 2020, nearly all weight at one site.

**Planned: do two whales go down and up in the same minutes?** 2017-2018 and 2019-2020 together: **+0.17 (0.07 to 0.32), held**, 946 pairs on 45 station-days. Whales three days apart: 95% below +0.07. But whales of other recordings, 12 to 90 minutes away, are as alike. On the same days the difference is -0.02 (-0.11 to +0.05). So it is not diving together.

**After the score: four measures, one yardstick**

| Second whale from | Course | Depth | Down or up | Pace |
| --- | --- | --- | --- | --- |
| the same recording | +0.53 (0.29 to 0.83) | +0.48 (0.28 to 0.72) | +0.13 (0.01 to 0.26) | +0.46 (0.29 to 0.69) |
| 0.2 to 1.5 hours away | +0.30 (0.17 to 0.41) | +0.25 (0.12 to 0.39) | +0.17 (0.06 to 0.31) | +0.36 (0.24 to 0.49) |
| the same, too far away to be the first one | +0.53 (0.34 to 0.74) | +0.38 (0.15 to 0.63) | +0.09 (-0.08 to 0.24) | +0.28 (0.15 to 0.43) |
| 1.5 to 6 hours away | +0.11 (0.02 to 0.20) | +0.10 (-0.04 to 0.24) | +0.12 (0.02 to 0.24) | +0.21 (0.09 to 0.37) |
| three days away or more | 0.00 | -0.03 | -0.01 | -0.02 |

0 is no relation, about 1 the same. "Too far away" is further than one could swim at 2 m/s in the time between, and more than 2.4 km in the same recording. The recorder knows no individuals.

**A forecast that looks only back** (asked for in review, exploratory). A whale is foretold from those heard 0.2 to 1.5 hours before it, with weights fitted on 2018-2019. Squared error in the other two seasons against the usual value of the site:

| | All earlier whales | Only those too far away to be the same one |
| --- | --- | --- |
| Course | -13% (-17 to -9) | -8% (-11 to -5) |
| Depth | -18% (-24 to -10) | -3% (-4 to -1) |
| Down or up | -5% (-7 to -3) | -2% (-6 to 0) |
| Pace | -15% (-21 to -11) | -6% (-11 to -2) |

- **The depth forecast by a stricter rule (added 2026-12-24):** whole tracks, checked echoes, the later whale farther away than 2.5 m/s for the wait and 300 m. Correlation +0.29 (0.23 to 0.42), without the two heaviest days +0.32 (0.17 to 0.46), 12% (7 to 18%) off the squared error. **Most of the difference to the 3% above is the shorter wait**, 1 to 45 minutes instead of 12 to 90: waits of 12 minutes or more leave 2% (-4 to 17%), different recordings 9% (4 to 18%). The rule was frozen in 46780b675 and scored once. These are the same recordings, so it is a repeat and no independent confirmation.
- **It does not tell the whales of one recording apart.** @lwroo gave all whales of a recording one forecast, the mean of theirs, and it did better: pace -16% and -7% instead of -15% and -6%. `scene.py` gives the same, and the same for depth.
- **Why do they click alike?** Second plan, `cause-plan.md`, commit 84fc9e65b, scored once on the two test seasons. Deeper whales click faster, -0.15 (-0.28 to -0.02), held. But the likeness of pace within 1.5 hours does not come from a shared depth: +0.45 with it, +0.50 (0.36 to 0.69) without, held. Whether the time of day adds a little to pace is undecided, +0.07 (0.00 to 0.14). It does nothing visible for depth.
- **Tagged whales agree:** @AndreyBobrov finds in #2003 that the hunting pace of a companion goes along in the same hunt (+0.35) and about two thirds as well in the hunt before or after (+0.22). Whether the same hunt adds anything is open for pace. (Corrected, we had cited +0.45 and +0.36.) For depth @katymyk (#2040) and @Danikanik (#1566) see more in the same dive, about half of it. So for close companions the moment does count in depth.
- **Other places, one measure each and without distances:** course at Virginia canyons and Hatteras, pace in the Gulf of Maine and off California. Whales of different recordings up to 1.5 or 2 hours apart are alike everywhere. After six hours to a day it is gone, except at Hatteras in two seasons.
- **Tried to break it:** echoes excluded by bearing, one constant distance for each whale (+0.18), the three heaviest days left out one by one (+0.18 to +0.19), the same whale heard twice (row three), distance from the recorder taken out.
- **Range corrected** after @GusevV1987 found a fault in it (#2272): planned test +0.15 (0.06 to 0.30), all verdicts stay. The forecast table here has the right range, the other tables are as first scored. `range-fix/` has the outputs. Making `experiments/depth-ahead/whales.csv` again needs `echo_check.py` of #2272.
- **Weakest points:** one site gives 86 to 88% of the weight, 92 to 96% among whales too far apart to be one. The four-way comparison and the forecast came after the score. Mean of the four measures, the same recording less an hour apart, for such whales: +0.21 (0.08 to 0.41) in the test seasons, -0.04 (-0.19 to 0.09) in 2018-2019. A lead that did not repeat, and the open end for a listener.
- **What would refute it:** at another site with distances, whales an hour apart, too far away to be one, that are no more alike than whales of other days.
- **Of use to others:** a whale of the same place heard 12 to 30 minutes earlier is a fair control for any claim that a neighbour helps to forecast a whale.
- **Sources:** SADEON in SOURCES.md. No audio included.
- **Replay:** `experiments/README.md#an-hour-not-a-moment`, one minute from the tables. No manual step.

## Before requesting review

- [x] I linked this PR and its owner in LOG.md and updated the open track.
- [x] I added a dated entry in DISCOVERY_REVIEWS.md with this PR link.
- [x] I checked the README discovery table and edited it only if a finding changed.
- [x] I updated the SOURCES.md use log and checked researcher credit, even for reused inputs.
- [x] I kept earlier results and linked any correction or failed theory.
- [x] I checked that no private, sensitive or unlicensed files are in the diff.


🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Vqa8tJKbwkNCjgzPtyBBMv
