<!-- Title: [T-1977] The main tide is not what carries hunting whales on their common course -->
Rules out a rival explanation of #1254. Independent of #1522 and #1782, merges in any order.

## One claim

- **ID:** T-1977. Parent: T-1254.
- **Owner:** @abarsegov. The question came from @yesetsissenov.
- **Agent:** Claude Code designed the method, ran it and planted tides to see what it can find. @siriusfreak recounted every number from the tables. The wording was then narrowed.
- **Type:** planned test of a rival explanation, on recordings used before for the common course but never by phase of a tide.
- **After this PR a reader should believe:** the main tide of 12.42 hours (M2) is not the main reason why hunting whales at Blake Escarpment share a course. A current locked to it makes up at most about a quarter of the shared velocity, which is half of the common speed. Daily tides are not ruled out. The common course is still a shared situation and no evidence of listening.

The README table and the progress bar are unchanged.

## Evidence

- **Idea:** a regular tide returns on the clock for months. If it carries the whales, whales of different days swim alike at the same phase of the tide and opposite ways half a period later.
- **Plan:** `experiments/adeon/tide-plan.md`, committed as 347015f9 on branch `claude/adeon-tide` at 23:26 UTC and carried over unchanged, minutes before the two test seasons were scored by the tide. The order rests on our own time stamps.
- **Rule:** in both test seasons the strongest tide still allowed has to be below half of the shared velocity.
- **Result:** 2019-2020 -0.012 m²/s² (44 station-days), excluded from 0.01 up, limit 0.087. 2017-2018 +0.017 (40 station-days), excluded from 0.12 up, limit 0.211. The shared velocities are +0.173 and +0.422.
- **Changed after the score, to our disadvantage:** a value below 0 now counts as 0. The first limit becomes 0.04 instead of 0.01.
- **Sensitivity:** a planted tide of 0.09 comes back as +0.03 to +0.16 in 90% of draws, none as -0.01 to +0.02.
- **A second prediction failed:** the swing of the course within a visit, +0.170 in development, is -0.012 (-0.153 to 0.079) in the test seasons.
- **Added on 2026-12-23, a second planned test:** does the same tide set how deep they hunt? Plan `tide-depth-plan.md`, committed as e59e87e0b before the test depths were looked at by tide. **+30 m (3 to 57)** at the phase foretold, 2,372 whales on 127 days. Passed narrowly. Without one visit +22 m (-6 to 51). Sound bent by the layers of the water could make 6 to 21 m of it, and whales within 1.5 km, where it could not, are too few (+12 m, -31 to 56). At most about 7% of the depth that whales share. Page: `theories/current/tide-depth.md`.
- **Range corrected** after @GusevV1987 found a fault in it: the tide is excluded from 0.04 and 0.14 up, half of the shared velocity is 0.101 and 0.219. The verdict stays.
- **Weakest points:** tides inside the ocean can lose their phase within days, and this test would miss them. In 2017-2018 the daily tides K1 and O1 could be as strong as 0.36 and 0.23. The failed second prediction rests on one run of days. One site.
- **Data:** `tide-development.csv` and the three `tide-depth-*.csv` are new. `season-windows.csv` is the same file as in #1522. No audio needed.
- **Sources:** SADEON in SOURCES.md.
- **Replay:** `experiments/README.md#a-tide-instead-of-whales`, ten minutes. No manual step.

## Before requesting review

- [x] I linked this PR and its owner in LOG.md and updated the open track.
- [x] I added a dated entry in DISCOVERY_REVIEWS.md with this PR link.
- [x] I checked the README discovery table and edited it only if a finding changed.
- [x] I updated the SOURCES.md use log and checked researcher credit, even for reused inputs.
- [x] I kept earlier results and linked any correction or failed theory.
- [x] I checked that no private, sensitive or unlicensed files are in the diff.


🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Vqa8tJKbwkNCjgzPtyBBMv
