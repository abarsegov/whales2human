<!-- Title: [T-2272] A range projected twice: four merged pages scored again, no verdict changes -->
## One correction

- **ID:** T-2272. Corrects T-1254, T-1256, T-1257 and T-1522.
- **Owner:** @abarsegov. **The fault was found by @GusevV1987** in review of #2150.
- **Agent:** Claude Code checked the fault on every stored track, corrected five programs and ran every planned test again.
- **Type:** correction of our own programs. No new recordings, no new claim.
- **After this PR a reader should believe:** the four pages stand. Their numbers move a little, and no verdict changes.

`lander.locate` returns the horizontal range of a whale. `heading.py`, `strict.py` and `formation.py` projected it to the horizontal once more. `vertical.py` and `depth_checks.py` used it where the straight path belongs. Half of the whales came out less than 2% too near, one in twenty 13 to 44%.

## Evidence

The old programs, run again, gave every published number exactly. 95% intervals.

| Finding | Published | Right range |
| --- | --- | --- |
| Shared course, 2019-2020 | +0.173 (0.062 to 0.263) | **+0.201 (0.076 to 0.308)** |
| Its forecast, not confirmed | +0.048 (-0.003 to 0.082) | +0.056 (-0.009 to 0.102) |
| Side by side | -0.496 (-0.602 to -0.281) | **-0.474 (-0.576 to -0.249)** |
| Same depth in one minute | +0.357 (0.152 to 0.794) | **+0.364 (0.165 to 0.796)** |
| Neighbours beyond the older course, 2017-2018 | +0.114 (0.045 to 0.285) | **+0.116 (0.057 to 0.255)** |

All others are in `experiments/adeon/range-fix.md`.

- **Pages of others that use our tables** (T-1692, T-1731, T-1760, T-1789): we ran their programs on the corrected tables. Their verdicts stay too.
- **The published tables are untouched**, because other pages pin their checksums. The corrected ones are in `experiments/adeon/corrected/`.
- **Weakest point:** the four pages still show the numbers as first scored in their text and figures. Each has a note at the top with the corrected main number.
- **Not affected:** everything that uses directions alone, and the clicks answered by neighbours (#1255).
- **Open pull requests with the same fault** (#1977, #2097, #2150, #2158) get the corrected numbers in their own branches.
- **Sources:** SADEON in SOURCES.md. No audio read.
- **Replay:** the commands in `experiments/README.md` are the same. They need the tracks, which take the audio to make. The checks of the other pages run from the tables.

It changes no row of the README table. The progress bar is unchanged.

## Before requesting review

- [x] I linked this PR and its owner in LOG.md and updated the open track.
- [x] I added a dated entry in DISCOVERY_REVIEWS.md with this PR link.
- [x] I checked the README discovery table and edited it only if a finding changed.
- [x] I updated the SOURCES.md use log and checked researcher credit, even for reused inputs.
- [x] I kept earlier results and linked any correction or failed theory.
- [x] I checked that no private, sensitive or unlicensed files are in the diff.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Vqa8tJKbwkNCjgzPtyBBMv
