<!-- Title: [T-1978] At some sites whales heard within hours click at a similar pace, not confirmed at Blake Escarpment (main test) -->
Uses the whale tracks of #1782 and contains its commits. Best reviewed after #1782.

## One claim

- **ID:** T-1978. Related: T-1254, T-1257, T-1646.
- **Owner:** @abarsegov
- **Agent:** Claude Code found the pattern, wrote the plans, scored each test once and tried to break the result. @siriusfreak recounted all numbers from the tables with their own code, and their review narrowed the claim.
- **Type:** new finding with three planned tests on recordings whose paces nobody had compared, and a planned test of one rival, body length.
- **After this PR a reader should believe:** the main planned test did not confirm a common pace at Blake Escarpment. Two others at four sites did. Where it holds it is a matter of place and day: whales heard together are no more alike than whales of the same day in different recordings.

It adds a row to the README table. The progress bar is unchanged, because a common pace is a shared situation and no evidence that one whale listens to another.

## Evidence

- **Prediction:** the clicks of one whale tell how fast another whale near it will click.
- **Plan:** `experiments/adeon/pace-plan.md`, commit 1242d8c60, before the paces of 2017-2018 were compared. Test 3 was added after tests 1 and 2 were known, commit fb0869023, before its own paces were compared.
- **Measure:** likeness of the interval between clicks, 1 for equal pace, 0 for no relation. All pairs of one station-day are averaged first.

| Recordings | Score | Pairs, station-days | |
| --- | --- | --- | --- |
| 2018-2020, where we found it | +0.49 (0.37 to 0.60) | 3,372 on 113 | |
| Test 1, Blake Escarpment | +0.24 (-0.17 to 0.60) | 1,693 on 31 | **not confirmed** |
| Test 2, Hatteras and Jacksonville | +0.63 (0.21 to 0.88) | 54 on 15 | held |
| Test 3, Savannah Deep and Wilmington | +0.59 (0.36 to 0.76) | 160 on 30 | held |
| Three tests together, no vote | +0.49 (0.28 to 0.65) | 1,907 on 76 | |

- **The planned forecast failed** in test 1: 29% more squared error than the mean of the season. In test 3 it removed 33%.
- **Being together adds nothing we can see:** one recording minus the same day in other recordings -0.04 (-0.13 to 0.06), 45 station-days. Found by @siriusfreak.
- **Plan and code differ in one detail,** found by @RenatBogdanov: which of two intervals the tolerance of a fifth refers to. With the plan's wording test 1 gives +0.40 (0.04 to 0.66) and would pass. We keep the verdict of the frozen code.
- **Tried to break it, after the scores:** no whale is counted twice, neither as an echo nor as a split train. Noise, loudness, missed clicks, time of day and time of year each leave +0.36 to +0.48. **Noise, loudness, gaps and clock taken out together, as planned, leave +0.07 (-0.24 to 0.40) in test 1, +0.25 (-0.15 to 0.69) in test 2 and +0.41 (0.18 to 0.58) in test 3.** Only test 3 stays above zero.
- **How long:** +0.49 in the same recording, +0.23 to +0.32 between 1.5 and 6 hours, near zero after a day, in both sets of recordings.
- **Is it size?** Planned separately, `experiments/adeon/length-plan.md`, commit 144d23433, before any length outside Blake Escarpment was computed. Body length is read from the pulses inside the clicks. With length taken out +0.37 (0.11 to 0.60) remains at other sites (140 pairs, 46 station-days, 128 of them with paces scored before), +0.31 (0.13 to 0.47) at Blake Escarpment. That rule is met. Two others are **not confirmed**: similar length within a company (+0.29, -0.03 to 0.61) and slower clicks of longer whales (+0.3%, -1.8 to 3.0 per 10%).
- **Weakest points:** the main test. The measure of length is rough, and at the other sites it told almost nothing about pace, so size keeps some room. The same food can explain a common pace. Whales at a similar depth are most alike, which speaks for food, but that was seen before it was tested.
- **Sources:** SADEON in SOURCES.md. Papers on pulse spacing and pace are cited there. No audio included.
- **Replay:** `experiments/README.md#shared-click-pace`, three minutes from the tables. No manual step.

## Before requesting review

- [x] I linked this PR and its owner in LOG.md and updated the open track.
- [x] I added a dated entry in DISCOVERY_REVIEWS.md with this PR link.
- [x] I checked the README discovery table and edited it only if a finding changed.
- [x] I updated the SOURCES.md use log and checked researcher credit, even for reused inputs.
- [x] I kept earlier results and linked any correction or failed theory.
- [x] I checked that no private, sensitive or unlicensed files are in the diff.


🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Vqa8tJKbwkNCjgzPtyBBMv
