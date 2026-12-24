<!-- Title: [T-2158] Whales that swim opposite ways hunt at a common depth too (frozen test, one site) -->
Builds on #2097 and #2150, and contains their commits. Please review those first. The right range needs #2272.

## One claim

- **ID:** T-2158. Parents: T-2097, T-1257, T-1978.
- **Owner:** @abarsegov.
- **Agent:** Claude Code made the rules on 2018-2019, froze them, scored two other seasons once and tried to break the result. @siriusfreak recounted the test from the tables.
- **Type:** planned test. The seasons had been used before for other questions. Pairs had never been sorted by whether they swim the same way.
- **After this PR a reader should believe:** at one site, two whales that hunt within 1.5 hours of each other share a depth even if they swim opposite ways. So a common depth needs no company that travels together.

**Withdrawn after review:** that whales on the same way click more alike. The planned test passed, but only because days with few pairs count for more. If every pair counts alike the difference is +0.04 (-0.05 to +0.28), and the mean gap between the paces is 0.68 on the same way and 0.65 on opposite ways.

No row in the README table. The progress bar is unchanged.

## Evidence

- **Plan:** `experiments/moves-together/company-plan.md`, commit d80277311.
- **Data:** whale tracks with distances from ADEON seafloor landers, nearly all at Blake Escarpment.

| 97.5% intervals, 2017-2018 and 2019-2020 | Same way | Opposite ways | Same less opposite |
| --- | --- | --- | --- |
| Depth | +0.44 (+0.20 to +0.70), 1,528 pairs | **+0.55 (+0.18 to +0.92)**, 512 pairs | -0.12 (-0.32 to +0.13) |
| Click pace | +0.48 (+0.30 to +0.72), 1,698 pairs | +0.31 (+0.17 to +0.45), 557 pairs | **+0.17 (+0.02 to +0.39)** |

The two bold cells were planned. With the range corrected (@GusevV1987): depth on opposite ways +0.59 (+0.20 to +0.98), pace difference +0.16 (+0.01 to +0.39). Under every weight of a day depth on opposite ways stays above zero, the pace difference does not. Whales three days apart: 0.00 to +0.01.

- **Other stations, exploratory:** ADEON 2017-2019 and three years at the Northeast Channel, click pace, same less opposite ways +0.37 (+0.24 to +0.51), in one recording +0.33 (+0.10 to +0.55). One whale heard twice inflates the first number. With pairs of one recording and later whales from behind it is +0.19 (+0.07 to +0.31). A whale that turned back can make that too small. ADEON 2019-2020, looked at first, +0.05 (-0.22 to +0.30). There the weight of a day does not matter (+0.35, +0.22 to +0.49, if every pair counts alike), and it comes from the Northeast Channel. Not a test: we saw the answer before the plan was committed, because a planted check was run on paces that were not shuffled. The clean test on five untracked recorders inside the Gulf of Maine, frozen in 6e34a87e5 (`gulf-plan.md`), gave **no verdict**: +0.50 (-0.05 to +1.24) in one recording, with only 28 pairs on opposite ways. With later whales from behind added -0.02 (-0.29 to +0.22), where we had predicted a difference.
- **One whale that turned back?** Nine in ten of these pairs come from two recordings. Two for certain: one recording +0.93 (+0.12 to +1.46), 49 pairs on 8 days, too far apart to be one +1.37 (-0.11 to +2.25), 51 on 6.
- **Two days carry much of it:** 10 and 11 September 2018 supply 296 of the 512 pairs. Without them depth on opposite ways is +0.33 (+0.10 to +0.63), in one recording +0.33 (+0.03 to +1.01) from 16 pairs (95%, `company_depth.py`).
- **Strongest rival for the depth:** an error that goes with the place. Less the usual depth at the same bearing and range, opposite ways still give +0.44 (+0.16 to +0.72). Less what other recordings of the same two hours foretell, nothing is left: it is the depth of the place and the hour.
- **Counterexample:** in 2019-2020 alone neither result stands by itself, +0.14 (-0.09 to +0.28) for depth and +0.14 (-0.10 to +0.40) for pace.
- **Not a current:** a steady one lasts for days and the tide comes back after 12 hours. In the Gulf of Maine the advantage of the same way is +0.46 up to 1.5 hours, -0.06 at 1.5 to 3, +0.08 around 6 and -0.04 around 12.
- **Weakest points:** one site for the planned part. Members of one company may cross each other for a while, so opposite ways do not prove two companies. The test finds a planted company depth in only 35% of runs, so depth may still be a little more alike in a company.
- **What would refute it:** another site with distances where whales on opposite ways do not share a depth, or do not click alike.
- **Sources:** SADEON and S-AEON in SOURCES.md. Five AEON recorders were read for the test in the Gulf of Maine.
- **Replay:** `experiments/README.md#must-whales-swim-the-same-way-to-be-alike`, four minutes from the tables. No manual step.

## Before requesting review

- [x] I linked this PR and its owner in LOG.md and updated the open track.
- [x] I added a dated entry in DISCOVERY_REVIEWS.md with this PR link.
- [x] I checked the README discovery table and edited it only if a finding changed.
- [x] I updated the SOURCES.md use log and checked researcher credit, even for reused inputs.
- [x] I kept earlier results and linked any correction or failed theory.
- [x] I checked that no private, sensitive or unlicensed files are in the diff.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Vqa8tJKbwkNCjgzPtyBBMv
