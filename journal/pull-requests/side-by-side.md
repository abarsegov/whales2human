<!-- Title: [T-1256] Hunting whales spread out side by side at depth, at one site -->
Builds on the shared-course PR, #1254. Please review that one first. The diff shows both until it is merged.

## One claim

- **ID:** T-1256. Parent: T-1254.
- **Owner:** @abarsegov
- **Agent:** Claude Code designed the method, ran it and tried to break it. No second person has checked it.
- **Type:** new finding, exploratory. Test days were dropped after the main site had been scored. Four of the seven planned test deployments met the entry rule.
- **After this PR a reader should believe:** while a group of sperm whales clicks at depth, a neighbour is usually to the side of a whale, seldom ahead or behind, as seen at one site.

It says nothing about how whales keep this shape. The progress bar is unchanged.

## Evidence

- **Prediction:** the mean of cos 2(angle between the line joining two whales and the group's course), weighted by squared group speed, is below 0. It fails if the 95% interval includes 0 or if 2.5% of random courses score as low.
- **Plan:** `experiments/adeon/formation-plan.md`, commit 5a6397be, before any track of the test recordings existed. The weighting was chosen on the 2018-2019 data. Later changes are listed there.
- **Result:** -0.496 (-0.602 to -0.281) in 781 pair-minutes on 27 station-days. Random courses at the same positions give -0.026, sd 0.131, none of 500 as low.
- **Is there a course at all?** Raised in review. With the course taken only from other recordings within 1.5 h, the score is -0.435 (-0.539 to -0.238), random daily courses -0.012, sd 0.177, p = 0.004. Without the heaviest day -0.351 (-0.448 to -0.179). Post hoc, `others.py`.
- **Could hearing geometry draw a rank?** Raised by @yesetsissenov. Whales from different days, each placed by its own group's course, score -0.124. The real pairs differ by -0.371 (-0.503 to -0.085). With the course from other recordings strangers score +0.117 and the difference is -0.549 (-0.668 to -0.317). Post hoc, `strangers.py`.
- **Data:** `formation-recordings.csv` has one row per recording with weight and score for three versions of the course. `test-files.csv` has SHA-256 of the audio files.
- **Counterexamples:** ten station-days score above 0 and carry 14% of the weight. In the Bahamas in 2002 the score is -0.185, which random courses reach 43% of the time.
- **Weakest point:** almost all weight comes from one site. SAV gives -0.189 (-0.694 to 0.856) with the course from other recordings and does not support it.
- **Sources:** SADEON, SMONACO in SOURCES.md. No audio or tracks included.
- **Replay:** `experiments/README.md#side-by-side-at-depth`. No manual step.

## Before requesting review

- [x] I linked this PR and its owner in LOG.md and updated the open track.
- [x] I added a dated entry in DISCOVERY_REVIEWS.md with this PR link.
- [x] I checked the README discovery table and edited it only if a finding changed.
- [x] I updated the SOURCES.md use log and checked researcher credit, even for reused inputs.
- [x] I kept earlier results and linked any correction or failed theory.
- [x] I checked that no private, sensitive or unlicensed files are in the diff.


🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Vqa8tJKbwkNCjgzPtyBBMv
