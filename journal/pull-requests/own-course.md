<!-- Title: [T-2311] Whales an hour apart may swim alike a little: clear only with both places together (two frozen tests, rule too easy) -->
Builds on #2233 and #2310, both merged.

## One claim

- **ID:** T-2311. Parents: T-2233, T-2022.
- **Owner:** @abarsegov. The question came from @siriusfreak in the [review of #2233](https://github.com/DenisSergeevitch/whales2human/pull/2233#pullrequestreview-6483641163).
- **Agent:** Claude Code froze the plan, scored it once in each of two samples and tried to break it. @siriusfreak and @ponikarovskii each recounted it with an own program and found the same numbers.
- **Type:** planned test. Courses and spacings were known apart from each other, nobody had set one beside the other outside 2022.
- **After this PR a reader should believe:** in the Gulf of Maine the course of a surely different whale 12 to 90 minutes earlier may tell a little about a whale's course. Both frozen tests met their rule, but the rule was too easy. With intervals made for so few weeks neither is clear of 0, and only both places together are, which was decided after the scores. That the other whale tells more than a whale's own past is not shown.

It adds one row to the README table. The progress bar is unchanged.

## Evidence

- **Plan:** `experiments/who/way-plan.md`, commit a79052b66.

| Rule, in this order | Inside the Gulf, main test | Entrance, 2023 to 2025 |
| --- | --- | --- |
| 1. Its own earlier course foretells the course | +0.49 (0.32 to 0.60), **held** | +0.32 (0.19 to 0.44), **held** |
| 2. Another whale's earlier course foretells it | +0.27 (0.00 to 0.53), 259 whales, **met the rule** | +0.21 (0.04 to 0.37), 401 whales, **met the rule** |
| Rule 2, widened for few weeks | **-0.14 to +0.67** | **-0.01 to +0.41** |
| 3. Share it adds, with the own course known | +0.13 (-0.04 to +0.34), **open** | +0.25 (0.03 to 0.46), **held, not claimed** |

+1 is always the way foretold, 0 no relation. 95% intervals, whole weeks drawn. Every foretold whale is one row, strong drifts weigh more.

- **The rule was too easy** (`way_width.py`, after #2716 by @cheack): 28 weeks inside are worth 8.8 equal ones, 38 at the entrance 18.0. Both places together +0.24, widened 0.06 to 0.42, random signs p 0.004. @DenisSergeevitch gets -0.11 to +0.65, +0.04 to +0.39 and +0.07 to +0.41 with another method. The own course stays clear at both places.
- **Why rule 3 is not claimed:** a drift of the bearing is measured badly. Noise alone would give another whale +0.15 and +0.14 beside the own past, even if it told nothing.
- **Draws and single weeks** (checks of @ponikarovskii, interval as planned): with other seeds it reaches 0 at the entrance in 0 of 500 and inside in 11% of 500, with one week left out in 0 of 38 and in 9 of 28. By plain count the other whale points the right way in 51% and 56%, so the likeness sits in the strong drifts.
- **Weakest point:** other weights. With every pair alike +0.17 (-0.09 to +0.52) and +0.14 (-0.01 to +0.30), with every day alike +0.16 (-0.05 to +0.36) and +0.07 (-0.06 to +0.19).
- **Strongest rivals:** one whale whose spacing is read wrongly when it turns its head, since whales on close bearings carry much of the result. Noise in the clicks almost never does that (none of 1,667 whales at the entrance, 0.2% of 588 inside). A current: at the entrance the tide has a part in it.
- **Later, three more recorders inside the Gulf** (#2388, reviewed and still open): rule 2 gave +0.24 (-0.09 to +0.52), 276 whales. The same number and again open.
- **What would decide it:** one more season at the entrance, rule 2 for whales 25 degrees away or more as the only rule. No likeness there would refute it.
- **Sources:** S-AEON in SOURCES.md, nothing new read. `experiments/who/way-recordings.csv` lists the 1,267 recordings behind rules 1 and 2, all with the MD5 of the archive, 632 with our SHA-256 too.
- **Replay:** `experiments/README.md#whose-past-foretells-the-course`, four minutes from the tables. No manual step.

## Before requesting review

- [x] I linked this PR and its owner in LOG.md and updated the open track.
- [x] I added a dated entry in DISCOVERY_REVIEWS.md with this PR link.
- [x] I checked the README discovery table and edited it only if a finding changed.
- [x] I updated the SOURCES.md use log and checked researcher credit, even for reused inputs.
- [x] I kept earlier results and linked any correction or failed theory.
- [x] I checked that no private, sensitive or unlicensed files are in the diff.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Vqa8tJKbwkNCjgzPtyBBMv
