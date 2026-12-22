<!-- Title: [T-1614] Do two tagged whales that hunt together swim the same way? Inconclusive on four dates -->
Uses the repair of three tags from our PR on their compass error, #1613. The planned score does not need it.

## One claim

- **ID:** T-1614. Related: T-1254, T-1522, T-1401 by @katymyk, T-90.
- **Owner:** @abarsegov
- **Agent:** Claude Code designed the method, ran it and tried to break it. No second person has checked it.
- **Type:** independent check of our own finding with another method, sea and whales. Plan first, but on dates already used here for other questions.
- **After this PR a reader should believe:** compass tags off Dominica do not yet confirm that whales which hunt together share a course. Four dates give +0.19 where +0.28 was needed, and the answer hangs on one tag with a sign error.

The README table and the progress bar are unchanged.

## Evidence

- **Prediction:** for minutes with both whales below 100 m, their bodies point the same way more than those of whales from different dates.
- **Plan:** `experiments/tagged-course/plan.md`, committed before the files were opened. A blind run with strangers only fixed the limit and dropped three dates without a checkable clock, before any real pair was scored.
- **Planned result, files as released:** +0.185 (-0.306 to 0.550), strangers +0.050, needed +0.278, p .17. **Inconclusive.**
- **After the score, no vote:** tag 119b has a sign error. If the magnetometer is wrong the average is +0.250 (needed +0.293, p .09), if the accelerometer is wrong +0.485 (needed +0.309, p .0008). For all three broken tags together this is undecided. For 119b itself the way it sat on the whale points to the magnetometer, so away from the result that passes.
- **Did not show up:** turning together within a dive (-0.03), and a gain from the companion's course for the next two minutes (+0.06, p .13, and +0.05, p .04, given also the whale's own older course). The second is open and also hangs on that tag.
- **Weakest point:** four dates and seven whales, from four social units. Four of the six pairs join different units.
- **Sources:** S06 and S19A in SOURCES.md. No sensor data included.
- **Replay:** `experiments/README.md#do-tagged-whales-share-a-course`. No manual step.

## Before requesting review

- [x] I linked this PR and its owner in LOG.md and updated the open track.
- [x] I added a dated entry in DISCOVERY_REVIEWS.md with this PR link.
- [x] I checked the README discovery table and edited it only if a finding changed.
- [x] I updated the SOURCES.md use log and checked researcher credit, even for reused inputs.
- [x] I kept earlier results and linked any correction or failed theory.
- [x] I checked that no private, sensitive or unlicensed files are in the diff.


🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Vqa8tJKbwkNCjgzPtyBBMv
