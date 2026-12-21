<!-- Title: [NEW] Hunting whales spread out side by side at depth -->
Builds on the shared-course PR. Please review that one first. The diff shows both until it is merged.

## One claim

- **ID:** new track, takes the PR number. Parent: shared course.
- **Owner:** @abarsegov
- **Agent:** Claude Code designed the method, ran it and tried to break it. No second person has checked it.
- **Type:** new finding, interim. Please keep it as a draft until the four remaining deployments are scored.
- **After this PR a reader should believe:** while a group of sperm whales clicks at depth, a neighbour is usually to the side of a whale, seldom ahead or behind.

It says nothing about how whales keep this shape. The progress bar is unchanged.

## Evidence

- **Prediction:** the mean of cos 2(angle between the line joining two whales and the group's course), weighted by squared group speed, is below 0. It fails if the 95% interval includes 0 or if 2.5% of random courses score as low.
- **Plan:** `experiments/adeon/formation-plan.md`, commit 5a6397be, before any track of the test recordings existed. The weighting was chosen on the 2018-2019 data. Later changes are listed there.
- **Result:** -0.504 (-0.614 to -0.272) in 778 pair-minutes on 26 station-days. Random courses at the same positions give -0.014, sd 0.137, none of 500 as low.
- **Counterexamples:** nine station-days score above 0 and carry 13% of the weight. In the Bahamas in 2002 the score is -0.185, which random courses reach 43% of the time.
- **Weakest point:** almost all weight comes from one site.
- **Sources:** SADEON, SMONACO in SOURCES.md. No audio or tracks included.
- **Replay:** `experiments/README.md#side-by-side`. No manual step.

## Before requesting review

- [ ] I linked this PR and its owner in LOG.md and updated the open track. (Rows are in place. They need the PR number.)
- [ ] I added a dated entry in DISCOVERY_REVIEWS.md with this PR link. (Entry is in place. It needs the PR number.)
- [x] I checked the README discovery table and edited it only if a finding changed.
- [x] I updated the SOURCES.md use log and checked researcher credit, even for reused inputs.
- [x] I kept earlier results and linked any correction or failed theory.
- [x] I checked that no private, sensitive or unlicensed files are in the diff.


🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Vqa8tJKbwkNCjgzPtyBBMv
