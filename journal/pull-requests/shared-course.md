<!-- Title: [T-1254] Whales that hunt at the same time tend to share a course, at one site -->
## One claim

- **ID:** T-1254. Related: #1060 (first recipient test on these landers), T-95.
- **Owner:** @abarsegov
- **Agent:** Claude Code designed the method, ran it and tried to break it. No second person has checked it.
- **Type:** new finding, with one correction after scoring. Four of the seven planned test deployments met the entry rule, and nearly all data come from one of them.
- **After this PR a reader should believe:** sperm whales that click at the same time at depth tend to share a course, as seen at one site. A forecast of a whale's next two minutes from the others' movement was **not confirmed**.

It does not show that whales listen to each other. The progress bar is unchanged.

## Evidence

- **Prediction:** at each moment, from the bearing of the neighbours' clicks in the last four minutes, a whale's sideways movement in the next two. It fails if the 95% interval of the gain over the whale's own history includes 0, or if neighbours from another day do as well.
- **Plan:** `experiments/adeon/heading-plan.md`, commit bd52843d, before any track of the test recordings existed. Two later changes are listed there. One was made after the first test site had been scored: we dropped days on which two landers recorded side by side.
- **Result:** shared velocity +0.173 m²/s² per component (0.062 to 0.263) in 2,830 pair-windows on 31 station-days. Two days carry 53% of the weight. Without them +0.088 (0.016 to 0.227).
- **The forecast, corrected 2026-12-22:** the planned version removed 7.3% of the error (3.1 to 9.7), but it looked a few seconds ahead through smoothing. Without that 4.8% (-0.3 to 8.2), so **this part of the plan counts as not confirmed**. Partial r +0.22 (0.10 to 0.28). Neighbours from other recordings of the same day give +0.04 (p = 0.0005).
- **Beyond an old plan:** given the course of the group in the previous 1.5 h, the neighbours still add, partial r +0.144 (0.005 to 0.253) without the leak. Exploratory. We froze it for the four deployments left, and they gave no forecast, so it is untested.
- **Second place:** Bahamas 2002, predictions written before the audio was opened. Three whales 1.3 to 4.9 km apart swam within 13 degrees of each other at 1 m/s for 16 to 17 minutes (p = 0.004). One encounter, joined by a rule written after we had seen the tracks, and void under the strictest one.
- **Strongest rivals:** a shared destination or prey layer (open), a current, also one that turns with the day (the model test in #1522 makes it unlikely), a longer memory of the whale's own path (open).
- **Data:** `heading-windows.csv` (one row per whale and 30 s), `heading-pairs.csv`, `heading-forecasts.csv` and `heading-recordings.csv`. `python3 heading_tables.py replay` scores them without the audio in 15 seconds. `test-files.csv` has SHA-256 of the 439 audio files.
- **Fading:** at 4 to 12 hours the shared velocity is -0.085 (-0.127 to -0.021).
- **Weakest point:** with pairs at least 15 degrees apart the shared velocity is +0.101 (-0.034 to 0.188), and without the two heaviest days +0.001 (-0.090 to 0.143). One site gives 98% of the pair-windows. VAC, HAT and JAX failed the entry rule, and CHB added one recording with a doubtful vertical (without it +0.165).
- **Sources:** SADEON, SMONACO, SAUTEC in SOURCES.md. No audio or tracks included.
- **Replay:** `experiments/README.md#shared-course`. No manual step.

## Before requesting review

- [x] I linked this PR and its owner in LOG.md and updated the open track.
- [x] I added a dated entry in DISCOVERY_REVIEWS.md with this PR link.
- [x] I checked the README discovery table and edited it only if a finding changed.
- [x] I updated the SOURCES.md use log and checked researcher credit, even for reused inputs.
- [x] I kept earlier results and linked any correction or failed theory.
- [x] I checked that no private, sensitive or unlicensed files are in the diff.


🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Vqa8tJKbwkNCjgzPtyBBMv
