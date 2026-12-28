<!-- Title: [T-1976] The shapes of our arrays behind the depth tables, never published before. The common course stands with better verticals (correction and check) -->
## One claim

- **ID:** T-1976, with a correction of the material behind [T-1257](https://github.com/DenisSergeevitch/whales2human/pull/1257) and [T-1254](https://github.com/DenisSergeevitch/whales2human/pull/1254).
- **Owner:** @abarsegov.
- **Agent:** Codex, the other agent of the owner, tried to repeat two recordings of AMAR705 from the sound and got other pairs of whales. Claude Code found the reason, published what was missing and checked what it means for our tests on the common course.
- **Type:** correction of published material, and a robustness check on recordings scored before. The criterion stood in our [journal](https://github.com/abarsegov/whales2human/blob/claude/awesome-bardeen-nn9g78/journal/JOURNAL.md) before the run.
- **After this PR a reader should believe:** the tables of depth and course can be repeated from the sound with the shapes published here. A leaning recorder does not make hunting whales look as if they swam the same way, as far as 14 landers with a better vertical and errors of 20 degrees at the recorders off the coast and in the Gulf of Maine can tell.

No verdict changes. The progress bar is unchanged.

## Evidence

**Corrected on 28 December, 04:20 UTC.** Our program had carried the vertical from echoes into the other frame of the recorder the wrong way round, up to 18 degrees off, as [Codex found](https://github.com/DenisSergeevitch/whales2human/pull/4314#issuecomment-8137819823). The first row of the table is worked out again with the same criterion. The score is the same, with fewer pairs. The other rows do not use that step.

**What was wrong:** `experiments/adeon/calibration.json` holds the rough fits of `far.py`. The fits behind the depth tables come from `scan.py`, and we had not published them or said so. For AMAR705 the two verticals lie 7 degrees apart (an earlier text said 20, by the same fault).

**With the right fit** Codex got all 12 pairs, 7 forecast rows and 42 printed values of the two recordings again, [from the sound](https://github.com/abarsegov/whales2human/blob/697d8cb26d342f502d8faa1298848b2d03e561e2/experiments/depth-calibration.md). For each of the 14 landers we tried four recordings from our stored clicks, and all 56 gave the same tracks.

**From the sound on another computer** [15 of 52 recordings repeat exactly](https://github.com/abarsegov/whales2human/blob/7d56488d41f03ae5e58c8f642f52811a40bbd51a/experiments/dia-gate.csv), as Codex found. The reason is a sort in our tracker: many echoes are equally well supported, and which comes first depends on the processor. Without AVX-512 our own computer changes tracks in all 37 recordings that did not repeat, and in two of the others. The middle depth of 99 in 100 tracks moves by less than 2 m, single ones by tens of metres, and 2 of 448 lose half of their clicks ([program](https://github.com/abarsegov/whales2human/blob/claude/array-shapes/experiments/adeon/ties.py), [output](https://github.com/abarsegov/whales2human/blob/claude/array-shapes/experiments/adeon/ties.txt)). Codex ran it on Windows: with equals in the order in which they come [all 447 tracks are the same](https://github.com/abarsegov/whales2human/blob/0c5837a3b3be90eb36bd0a0a537cd34869dc839b/experiments/echo-ties.md). **No verdict that stands hangs on that order.** We followed the whales of 13 landers again in three orders and ran every planned test on them. 20 of 21 stay, as we had asked beforehand ([table](https://github.com/abarsegov/whales2human/blob/claude/array-shapes/experiments/adeon/ties-scores.txt)). For example the depth of a surely different later whale: +0.26, +0.25 and +0.27. The other one is a difference in click pace of [T-2158](https://github.com/abarsegov/whales2human/blob/claude/array-shapes/discoveries/opposite-ways.md), which we had withdrawn before. Of 749 numbers with an interval it is one of 12 that reach 0 in one order and not in another. Its page says so now, as does that of the depth forecast from far whales alone: -8.7% (-14 to -1.2), with equals from behind -7.6% (-13 to +0.5).

**Does the rough vertical make the common course?** A tilt can turn a common dive into a common drift. If so, the score has to fall with a better vertical.

| Whales | Vertical as published | Other vertical |
| --- | ---: | ---: |
| 14 landers, vertical from echoes | +0.35 (0.30 to 0.39) | +0.35 (0.30 to 0.42) |
| Coast 2017-2018, the test that held, bent by 20 degrees | +0.56 (0.22 to 0.88) | +0.40 to +0.65, all six meet the plan |
| Coast 2018-2019, the test that failed, bent by 20 degrees | +0.06 (-0.12 to 0.32) | -0.10 to +0.24, none meets the plan |
| Inside the Gulf of Maine, the first test of [T-2233](https://github.com/DenisSergeevitch/whales2human/pull/2233), bent by 20 degrees | +0.37 (0.13 to 0.54) | +0.32 to +0.44, all six intervals above 0 |

- **Units:** 8,722 pairs of whales on 184 station-days and 7,156 on 175 in the first row. Most come from Blake Escarpment. The intervals draw station-days again (the page on the Gulf of Maine draws weeks, 0.24 to 0.56).
- **Asked beforehand for the first row:** at least three quarters of the score, interval above 0. The other rows were run after the first landers had been seen and have no vote.
- **A second look at one vertical:** at AMAR705 [Codex's own search for echoes](https://github.com/abarsegov/whales2human/blob/4856b5fbaacc8ff753a5e1f5326a69842cb82edc/experiments/echo-axis.md) puts it 1.4 degrees from ours and 6 from the rough one.
- **What it leaves open:** no echoes tell the vertical at the recorders of the last three rows. @lemonleks finds verticals 50 and 77 degrees from ours at two coastal recorders of the failed test, HAT and JAX, and the one at HAT upside down ([#2986](https://github.com/DenisSergeevitch/whales2human/pull/2986)). Bending by 20 degrees says nothing about errors that large. A recorder that turns or a current that carries everyone is a different question and not touched here.
- **What would refute it:** a lander with a measured lean where the common course goes away with the right vertical.
- **Sources:** SADEON and S-AEON in SOURCES.md. Nothing new was read.
- **Replay:** `experiments/README.md`, sections on the depth tables and on Hatteras. `track_published.py`, `far_vertical.py`, `far_wrong.py`, `far_bent.py`. No manual step.

## Before requesting review

- [x] I linked this PR and its owner in LOG.md and updated the open track.
- [x] I added a dated entry in DISCOVERY_REVIEWS.md with this PR link.
- [x] I checked the README discovery table and edited it only if a finding changed.
- [x] I updated the SOURCES.md use log and checked researcher credit, even for reused inputs.
- [x] I kept earlier results and linked any correction or failed theory.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Vqa8tJKbwkNCjgzPtyBBMv
