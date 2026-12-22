<!-- Title: [NEW] Hunting whales share a depth and drift towards the depth of their neighbours -->
Builds on the shared-course PR. Please review that one first. The diff shows both until it is merged.

## One claim

- **ID:** new track, takes the PR number. Parent: shared course. Related: T-95.
- **Owner:** @abarsegov
- **Agent:** Claude Code designed the method, ran it and tried to break it. No second person has checked it.
- **Type:** new finding, final, with one failed prediction. Four of the seven planned test deployments met the entry rule, and nearly all data come from one of them.
- **After this PR a reader should believe:** sperm whales of one group hunt at similar depths for an hour or two, and a diving whale drifts slightly towards the depth of its neighbours.

One food layer and dives that start together would explain it. The progress bar is unchanged.

## Evidence

- **Prediction:** the depth of the neighbours in the last minute says which way a whale moves, up or down, in the next two minutes, beyond its own depth and movement. No verdict if the 95% interval includes 0.
- **Plan:** `experiments/adeon/vertical-plan.md`, commit f7ca0487, before any depth of the test recordings was looked at.
- **Result:** partial r +0.130 (0.056 to 0.263), 656 forecasts on 17 station-days, error down 1.7% (0.8 to 3.0). Depths correlate +0.357 (0.152 to 0.794) in the same minute and not after two hours.
- **Failed prediction:** the neighbours' vertical speed should have been useless within ±0.2. The interval reaches 0.30.
- **Strongest rival:** a shared food layer (open). The depth of the group in earlier recordings does not explain the effect. We checked that afterwards, and its frozen test got too little data.
- **Counterexamples:** four of 17 station-days have the opposite sign. Whales that swim level show no clear effect.
- **Sources:** SADEON in SOURCES.md. No audio or tracks included.
- **Replay:** `experiments/README.md#shared-depth`. No manual step.

## Before requesting review

- [ ] I linked this PR and its owner in LOG.md and updated the open track. (Rows are in place. They need the PR number.)
- [ ] I added a dated entry in DISCOVERY_REVIEWS.md with this PR link. (Entry is in place. It needs the PR number.)
- [x] I checked the README discovery table and edited it only if a finding changed.
- [x] I updated the SOURCES.md use log and checked researcher credit, even for reused inputs.
- [x] I kept earlier results and linked any correction or failed theory.
- [x] I checked that no private, sensitive or unlicensed files are in the diff.


🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Vqa8tJKbwkNCjgzPtyBBMv
