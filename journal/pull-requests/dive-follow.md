<!-- Title: [T-1523] A sperm whale's dive start is not followed by another's within two minutes -->
## One claim

- **ID:** T-1523. Related: T-373 by @ildarshidullin-png, T-1229 by @gulldan, T-1284, check A5 of T-429 by @lazarevtill.
- **Owner:** @abarsegov
- **Agent:** Claude Code designed the method, ran it and tried to break it. No second person has checked it.
- **Type:** failed prediction on new encounters, scored once under a plan committed before any dive start was extracted from the test recordings.
- **After this PR a reader should believe:** two sperm whales heard by one recorder do not go down on each other's cue. If one dive start in four were followed within two minutes, we would have seen it.

The README table and the progress bar are unchanged.

## Evidence

- **Prediction:** after whale A's first click of a dive, or its silence at depth, whale B begins or stops clicking within 120 s more often than chance. B is at least 8 degrees away as seen from the recorder.
- **Plan:** `experiments/dive-starts/plan.md`, commit 965b08f8.
- **Comparison:** every event keeps its recording and takes the time of the same kind of event in another recording of the same recorder.
- **Result:** start then start 14 pairs within two minutes against 14.0 (ratio 1.00, 0.69 to 1.35, 36 pairs on 25 station-days). Silent then start 9 against 13.8 (0.65, 0.30 to 1.04). Silent then silent 11 against 13.3 (0.83, 0.56 to 1.07).
- **Sensitivity, corrected in review:** in 1,000 runs each a planted habit of 20% is found in 88, 82 and 19%, one of 25% in 98, 99 and 50%, one of 30% in 100, 100 and 77%. So 25% is excluded for the first two, and the third row gets no verdict on the plan's list of habits. The first version had 40 runs, as planned, and wrongly called 20% excluded. This assumes that we notice half of the followers.
- **All seasons together, description only:** ratios 0.95, 0.94 and 1.02 in 85, 147 and 66 pairs.
- **Weakest point:** close companions, nearer than 8 degrees, are left out. Most data come from one site.
- **Data:** `events.csv`, 1,272 starts and ends with file names. `starts.py --replay` scores it without the audio. `recordings.csv` lists all 12,478 recordings searched (25,894 files, 1,752 hours) with size and SHA-256, also those without a whale.
- **Sources:** SADEON in SOURCES.md. No audio included.
- **Replay:** `experiments/README.md#following-into-a-dive`. No manual step.

## Before requesting review

- [x] I linked this PR and its owner in LOG.md and updated the open track.
- [x] I added a dated entry in DISCOVERY_REVIEWS.md with this PR link.
- [x] I checked the README discovery table and edited it only if a finding changed.
- [x] I updated the SOURCES.md use log and checked researcher credit, even for reused inputs.
- [x] I kept earlier results and linked any correction or failed theory.
- [x] I checked that no private, sensitive or unlicensed files are in the diff.


🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Vqa8tJKbwkNCjgzPtyBBMv
