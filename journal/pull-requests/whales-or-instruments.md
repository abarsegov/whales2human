<!-- Title: [T-2135] An echosounder, a thermometer and a clock at the recorder do not foretell the course of hunting whales. Whales heard earlier do, but may be the same whales -->
Stands alone on `main`. It brings in a new source, the echosounders of the ADEON landers, and uses whale tables made for #1782, #1976 and #1978.

## One claim

- **ID:** T-2135. Parents: T-1254, T-1976, T-1978. Related: T-2097.
- **Owner:** @abarsegov.
- **Agent:** Claude Code found the echosounder files, made the rules on 2018-2019, froze them, scored two other seasons once and tried to break the result. @siriusfreak rebuilt the course test from the tables and got every number.
- **Corrected on 2026-12-23, our own finding:** the first version said that earlier whales foretell the next whale. We had not excluded one whale heard twice. A later whale behind the earlier one is another, unless the first turned back, and with only such pairs the gain is gone.
- **Type:** planned test. The instruments of the test seasons were unseen. The whales in them had been used before for other questions.
- **After this PR a reader should believe:** at two sites the likeness of hunting whales in course is not explained by what an echosounder, a thermometer and a clock at the recorder can see. It is not shown that whales listen.

It adds one row to the README table. The progress bar is unchanged.

## Evidence

- **Plan:** `experiments/instruments/plan.md`, commit 1844a4c33, before the echosounder files of 2017-2018 and 2019-2020 were opened.
- **Data:** 47,252 hours of upward echosounder and thermometer at Hatteras and Virginia Canyons, 2017 to 2020. Courses and paces of hunting whales at the same landers.
- **Question:** what foretells the next hunting whale better, the instruments or the whales heard 12 to 90 minutes earlier?

| Change of the squared error, 97.5% | Course, 655 whales in 64 weeks | Pace, 543 whales in 58 weeks |
| --- | --- | --- |
| All instruments | -0.2% (-2.8 to +2.9) | +1.5% (+0.2 to +3.9) |
| Earlier whales beyond all instruments | **-16.0% (-26.0 to -5.5)** | -24.8% (-48.2 to +10.6) |
| Verdict of the plan | **held** | **undecided** |
| Only earlier whales that this one comes from behind, 95%, not planned | +0.1% (0.0 to +0.2), 341 whales | |
| Earlier whales that may be the same, 95%, not planned | -20.9% (-30.8 to -10.5), 540 whales | |

- **Could the instruments have been found?** For pace yes: an effect of the echo or the temperature, planted as strongly as whales really resemble each other, takes off 33 to 38%. For course only if a reading means the same direction at both places (-16 to -30%, half as strong -3 to -12%). If it means another direction in each season the planned program would mostly miss it. So we gave each place its own answer, after the score: planted effects are found (-26 to -29%, half as strong -8 to -12%), and the real instruments give **+0.5% (-2.0 to +3.6)**.
- **Tried to break it:** a forest of trees instead of lines (instruments again nothing), every week left out in turn (course -14 to -18%), two whales of one recording, which are surely two.
- **Two for certain:** whales of one recording share a course, likeness +0.50 (+0.29 to +0.73). Whales of two recordings with the later one behind do not, +0.03 (-0.11 to +0.21). Companions that swim on are ahead, like the whale itself. In a simulated company with no whale counted twice those behind give -0.10, so this check cannot tell a company from one whale, and how much of the 16% is company stays open.
- **Counterexample:** beyond the instruments, earlier whales 60 degrees away or more and at most 45 minutes before add nothing, -0.5% (-7 to +9) for course. Over the whole 12 to 90 minutes this is open, as @lwroo showed.
- **Left out of the frozen program:** the echo at 125 kHz near the surface, found by @siriusfreak. With it the instruments give +0.4% (-2.7 to +4.0), the earlier whales -16.5% (-26.7 to -5.9). Verdicts unchanged.
- **Weakest points:** the echosounder sees the water above the recorder and not where the whales hunt. Currents were not measured.
- **What would refute it:** an instrument nearer to the whales that foretells their course as well as earlier whales do.
- **Of use to others:** an hourly table of echo strength, echo depth and bottom temperature, and a small reader for the raw files.
- **Sources:** SADEON, and new SADEONE, in SOURCES.md. No raw files included. SHA-256 of the 3,977 raw files behind the hours and of the two XML files in `experiments/instruments/inputs-sha256.csv`.
- **Replay:** `experiments/README.md#earlier-whales-or-instruments`, two minutes from the tables. No manual step.

## Before requesting review

- [x] I linked this PR and its owner in LOG.md and updated the open track.
- [x] I added a dated entry in DISCOVERY_REVIEWS.md with this PR link.
- [x] I checked the README discovery table and edited it only if a finding changed.
- [x] I updated the SOURCES.md use log and checked researcher credit, even for reused inputs.
- [x] I kept earlier results and linked any correction or failed theory.
- [x] I checked that no private, sensitive or unlicensed files are in the diff.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Vqa8tJKbwkNCjgzPtyBBMv
