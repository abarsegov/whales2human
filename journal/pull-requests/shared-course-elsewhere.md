<!-- Title: [T-1782] Hunting whales sharing a course: not confirmed at four other sites -->
Qualifies #1254. A planned test failed.

## One claim

- **ID:** T-1782. Parent: T-1254.
- **Owner:** @abarsegov
- **Agent:** Claude Code designed the measure, ran the test and checked whether it could have worked. @DenisSergeevitch repeated the score from the table. @ponikarovskii [checked the table against the sound](https://github.com/DenisSergeevitch/whales2human/pull/1782#issuecomment-8005830289) of ten recordings with a program of their own. @YevgeniyMovsesov [rebuilt the test from all 130 recordings](https://github.com/DenisSergeevitch/whales2human/pull/1782#pullrequestreview-6492334285), from the text of the plan alone.
- **Type:** failed prediction on new recordings, scored once under a plan committed before they were read.
- **After this PR a reader should believe:** the shared course of hunting whales stays a finding at one site. At four other recorders a planned test did not confirm it. Its absence there is not shown either, because days that the plan had left out do show it.

The README row of the shared course now says so. The progress bar is unchanged.

## Evidence

- **Prediction:** two whales that click at the same time drift the same way round a recorder when they are on the same side of it, and opposite ways on opposite sides. This needs directions only, no distance.
- **Plan:** `experiments/adeon/far-plan.md`, commit 3491da4b. One change before the score, commit 05143079: the calibration now fits into memory. The result is the same to the last bit on three recorders.
- **Data:** VAC, HAT, JAX and CHB, November 2018 to November 2019, 10,658 files, all listed with size and MD5 in `far-files.csv`. `far-sha256.csv` pins the 130 recordings with an eligible pair by SHA-256, 71 of the test days and 59 of the days left out.
- **Result:** +0.06 (-0.12 to 0.32) from 112 pairs on 29 station-days. Whales of other days in the same directions stay below +0.19 in 95% of draws, p .31. Both planned conditions are missed. The season seen before the plan gave +0.61 (0.46 to 0.74).
- **Could it have passed?** The same program gives +0.36 (0.30 to 0.44) and +0.33 (0.21 to 0.44) in two seasons at BLE, where the shared course is known from another method. 92% of samples of the test's size drawn from BLE pass, and 0.1% score +0.06 or less.
- **Against us, seen after the score:** the plan left out 43 station-days that #1060 and #1152 had used. 15 of them have a pair and give +0.54 (0.31 to 0.69). All days together give +0.27 (0.07 to 0.48). The gap between the two groups of days has p .027. We do not know the reason. The animals click alike on both.
- **Rebuilt from the sound by someone else:** @YevgeniyMovsesov gets +0.15 (-0.04 to 0.42) from 95 pairs on 22 station-days. The planned test fails there too. The left-out days are higher again, +0.35 (0.08 to 0.52), but the gap is smaller. The two results differ mainly at JAX, where the vertical of the recorder is not settled: only 19% of our 113 rows there match their clicks. With their value for JAX in our table @DenisSergeevitch gets +0.11 (-0.08 to 0.41). Without JAX our table gives +0.08 (-0.11 to 0.35).
- **One planned check would have turned the verdict:** the vertical of each recorder is fitted, not measured. With it wrong by 10 degrees in six directions the score is +0.03 to +0.25, and the fifth meets both conditions, +0.25 (0.06 to 0.54) against +0.24 for strangers. @DenisSergeevitch found it. The page now has the interval and the strangers' level for all six.
- **Weakest point:** VAC gives 24 of the 29 station-days. The measure cannot tell swimming from drifting in a current.
- **Sources:** SADEON in SOURCES.md. No audio included.
- **Replay:** `experiments/README.md#shared-course-at-other-sites`, one minute from the tables. No manual step.

Next is the unread season of 2017-2018 at the same sites, under a plan of its own.

## Before requesting review

- [x] I linked this PR and its owner in LOG.md and updated the open track.
- [x] I added a dated entry in DISCOVERY_REVIEWS.md with this PR link.
- [x] I checked the README discovery table and edited it only if a finding changed.
- [x] I updated the SOURCES.md use log and checked researcher credit, even for reused inputs.
- [x] I kept earlier results and linked any correction or failed theory.
- [x] I checked that no private, sensitive or unlicensed files are in the diff.


🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Vqa8tJKbwkNCjgzPtyBBMv
