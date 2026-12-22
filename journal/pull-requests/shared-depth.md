<!-- Title: [T-1257] Hunting whales share a depth, at one site -->
Builds on the shared-course PR, #1254. Please review that one first. The diff shows both until it is merged.

## One claim

- **ID:** T-1257. Parent: T-1254. Related: T-95, T-1401 by @katymyk.
- **Owner:** @abarsegov
- **Agent:** Claude Code designed the method, ran it and tried to break it. No second person has checked it.
- **Type:** new finding, with one failed prediction and one part corrected in review. Four of the seven planned test deployments met the entry rule, and nearly all data come from one of them.
- **After this PR a reader should believe:** sperm whales that click in the same minute hunt at similar depths, as seen at one site. In the planned test season range from the recorder may explain it, in two other seasons it does not. Whether a whale moves towards its neighbours' depth is **not settled**.

One food layer would explain it. The progress bar is unchanged.

## Evidence

- **Prediction 1:** depths of two whales in the same minute correlate, also after removing what range explains. Plan `experiments/adeon/vertical-plan.md`, commit f7ca0487. We knew the median depth difference of the test pairs, 121 m, and no other test depth.
- **Result 1:** +0.357 (0.152 to 0.794), 1,818 pair-minutes on 30 station-days. Range removed +0.187 (0.042 to 0.544). One day, 15 June 2020, supplies about half. Without it +0.208 (0.131 to 0.341).
- **Is it only range?** Raised by @yesetsissenov. Whales from two other days at the same ranges correlate +0.214. That leaves +0.136 (-0.125 to 0.545), and -0.014 (-0.160 to 0.099) without 15 June 2020. **So this season does not show a shared depth beyond range.** In 2018-2019 strangers give 0.00 and +0.42 (0.20 to 0.65) remains. In 2017-2018, scored in #1522, +0.23 (0.16 to 0.57) remains. Made after all scores, with `same_range.py`. 2018-2019 was the exploratory season, its rows are in `first-minutes.csv` and `first-pairs.csv`. 2017-2018 comes from #1522.
- **Prediction 2:** the neighbours' depth says which way a whale moves in the next two minutes. Planned result: partial r +0.130 (0.056 to 0.263), gain 1.7%.
- **Correction, 2026-12-22:** that forecast used the future through the range. With earlier clicks only: +0.131 (0.063 to 0.245), gain 1.5% (0.9 to 2.6), 629 forecasts on 16 station-days. In 2018-2019 only +0.035 (-0.080 to 0.128).
- **Strongest rival, raised by @palsol and in review:** the depth of the day. Neighbours borrowed from another recording of the same day give +0.037 (p = 0.051). With the ranges of both whales in the forecast +0.074 (0.002 to 0.197) remains, with their squares +0.044 (-0.040 to 0.177). The drift then failed in 2017-2018 (#1522).
- **Failed prediction:** the neighbours' vertical speed should have been useless within ±0.2. The interval reaches 0.30.
- **How long it lasts** we cannot say. Whales in later recordings can be the same animals.
- **Data:** `vertical-minutes.csv` has one row per whale and minute, and `python3 vertical_tables.py replay` scores it without the audio. `vertical-recordings.csv` has one row per recording, `vertical-forecasts.csv` all 629 strict forecasts, `test-files.csv` SHA-256 of the audio files.
- **Counterexamples:** four of 17 station-days have the opposite sign. No phase of the dive shows a clear effect.
- **Sources:** SADEON in SOURCES.md. No audio or tracks included.
- **Replay:** `experiments/README.md#shared-depth`. No manual step.

## Before requesting review

- [x] I linked this PR and its owner in LOG.md and updated the open track.
- [x] I added a dated entry in DISCOVERY_REVIEWS.md with this PR link.
- [x] I checked the README discovery table and edited it only if a finding changed.
- [x] I updated the SOURCES.md use log and checked researcher credit, even for reused inputs.
- [x] I kept earlier results and linked any correction or failed theory.
- [x] I checked that no private, sensitive or unlicensed files are in the diff.


🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Vqa8tJKbwkNCjgzPtyBBMv
