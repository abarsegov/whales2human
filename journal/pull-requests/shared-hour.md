<!-- Title: [T-2097] What hunting whales share lasts an hour or two: one whale tells how another will hunt later, not only at that moment -->
Stands alone on `main`. It puts the shared course (#1254), the shared depth (#1257) and the shared click pace (#1978) on one time scale.

## One claim

- **ID:** T-2097. Parents: T-1254, T-1257, T-1522. Related: T-1978, T-2069.
- **Owner:** @abarsegov.
- **Agent:** Claude Code wrote the plan, scored the test once and tried to break the result. No second person has checked it.
- **Type:** two planned tests and an exploratory comparison, on recordings used before for other questions.
- **After this PR a reader should believe:** at Blake Escarpment the likeness of hunting whales belongs to a place and an hour or two. Whales heard up to 1.5 hours apart, too far away from each other to be one animal, are alike in course, depth and pace. Being heard in the same minutes adds nothing certain.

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
| the same, certainly another whale | +0.53 (0.34 to 0.74) | +0.38 (0.15 to 0.63) | +0.09 (-0.08 to 0.24) | +0.28 (0.15 to 0.43) |
| 1.5 to 6 hours away | +0.11 (0.02 to 0.20) | +0.10 (-0.04 to 0.24) | +0.12 (0.02 to 0.24) | +0.21 (0.09 to 0.37) |
| three days away or more | 0.00 | -0.03 | -0.01 | -0.02 |

0 is no relation, 1 the same. "Certainly another whale" is further away than one could swim at 2 m/s in the time between.

- **Why do they click alike?** Second plan, `cause-plan.md`, commit 84fc9e65b, scored once on the two test seasons. Deeper whales click faster, -0.15 (-0.28 to -0.02), held. But the likeness of pace within 1.5 hours does not come from a shared depth: +0.45 with it, +0.50 (0.36 to 0.69) without, held. Whether the time of day adds a little to pace is undecided, +0.07 (0.00 to 0.14). It does nothing visible for depth.
- **Tagged whales agree:** @AndreyBobrov finds in #2003 that the hunting pace of a companion goes along almost as well one hunt earlier or later (+0.36) as in the same hunt (+0.45). For depth @katymyk (#2040) and @Danikanik (#1566) see more in the same dive, about half of it. So for close companions the moment does count in depth.
- **Other places, one measure each and without distances:** course at Virginia canyons and Hatteras, pace in the Gulf of Maine and off California. Whales of different recordings up to 1.5 or 2 hours apart are alike everywhere. After six hours to a day it is gone, except at Hatteras in two seasons.
- **Tried to break it:** echoes excluded by bearing, one constant distance for each whale (+0.18), the three heaviest days left out one by one (+0.18 to +0.19), the same whale heard twice (row three), distance from the recorder taken out.
- **Weakest points:** one site. The four-way comparison came after the score. Among certainly different whales the same recording scores 0.15 to 0.22 higher than an hour apart, with every interval including 0, so a small part that belongs to the moment is not ruled out.
- **What would refute it:** at another site with distances, different whales an hour apart that are no more alike than whales of other days.
- **Of use to others:** a whale of the same place heard an hour earlier or later is a fair control for any claim that a neighbour helps to forecast a whale.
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
