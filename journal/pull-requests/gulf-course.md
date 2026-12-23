<!-- Title: [T-2233] Whales inside the Gulf of Maine share a course, and the tide is not why (one frozen test held, one had too few whales) -->
Builds on #2022 and contains its commits. Please review that one first.

## One claim

- **ID:** T-2233. Parents: T-2022, T-1254, T-1977.
- **Owner:** @abarsegov.
- **Agent:** Claude Code froze three plans, scored each once and tried to break the results. No second person has checked it.
- **Type:** three planned tests on recordings never tracked for this question, and checks after them.
- **After this PR a reader should believe:** at three of five recorders inside the Gulf of Maine, sperm whales of one recording tend to swim the same way, and the tide does not carry them there. It is a shared situation. No contact between whales is shown.

It adds one row to the README table. The progress bar is unchanged.

## Evidence

- **Plans:** `experiments/aeon/inner-plan.md`, commit e7de3f6cc, `experiments/aeon/course-plan.md`, commit 97e29d12b, and `experiments/tide/plan.md`, commit 7bb136be3 with an addition in 11cb4c3d6. Each was committed before its score.
- **Data:** bearings of whales from AEON seafloor recorders, eight inside the Gulf and three years at its entrance, the Northeast Channel. Currents from two NOAA models.

| Planned test | Result | |
| --- | --- | --- |
| Course of two whales in one recording, five recorders | +0.37 (0.24 to 0.56), 238 pairs on 41 days, whales of other days as high in 0.05% of draws | **held**, we had expected it to fail |
| The same on three more recorders | +0.16, 22 pairs on 2 days, eight weeks needed | **no verdict** |
| Whales at the entrance run with the tide of the model, within 45 minutes | 0.8 hours early (0.1 to 1.4) | **not met**, by three minutes |
| The smaller tides of the model explain more | none of 2,000 random shifts as good | met |

- **Strongest rival for the course:** the water. At the entrance our measure sees the tide: whales three days apart or more are alike in the same phase (+0.036) and opposite half a period later (-0.034). Inside the Gulf the same curve is flat, and taking five tides out changes nothing beyond chance.
- **Not excluded:** currents that last some hours and do not keep step with the tide.
- **Counterexamples:** two of the five recorders gave five pairs together, four of them opposite to the finding. In 2023 whales 85 km inside the entrance did swing with the tide (p .005). That recorder is not part of the course tests.
- **Added after the score:** a second model with a cell at the recorder runs 0.3 hours earlier than the first. Near the sea floor it agrees with the whales (0.1 hours, -0.4 to 0.8). We chose that depth after we had seen the result.
- **Weakest points:** one test held and one could not decide. The north of the recorders is unknown, so "with the tide" and "against it" look the same.
- **What would refute it:** another season inside the Gulf with eight weeks of pairs and no common course, or a measured current that explains it.
- **Sources:** S-AEONP and S-GOMOFS in SOURCES.md.
- **Replay:** `experiments/README.md#course-inside-the-gulf-of-maine`, three minutes from the tables. No manual step.

## Before requesting review

- [x] I linked this PR and its owner in LOG.md and updated the open track.
- [x] I added a dated entry in DISCOVERY_REVIEWS.md with this PR link.
- [x] I checked the README discovery table and edited it only if a finding changed.
- [x] I updated the SOURCES.md use log and checked researcher credit, even for reused inputs.
- [x] I kept earlier results and linked any correction or failed theory.
- [x] I checked that no private, sensitive or unlicensed files are in the diff.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Vqa8tJKbwkNCjgzPtyBBMv
