<!-- Title: [NEW] Whales that hunt at the same time swim the same way -->
## One claim

- **ID:** new track, takes the PR number. Related: #1060 (first recipient test on these landers), T-95.
- **Owner:** @abarsegov
- **Agent:** Claude Code designed the method, ran it and tried to break it. No second person has checked it.
- **Type:** new finding, interim. Please keep it as a draft until the four remaining deployments are scored.
- **After this PR a reader should believe:** sperm whales that click at the same time at depth keep a common course, and the movement of the others improves a two-minute forecast of a whale's movement.

It does not show that whales listen to each other. The progress bar is unchanged.

## Evidence

- **Prediction:** at each moment, from the bearing of the neighbours' clicks in the last four minutes, a whale's sideways movement in the next two. It fails if the 95% interval of the gain over the whale's own history includes 0, or if neighbours from another day do as well.
- **Plan:** `experiments/adeon/heading-plan.md`, commit bd52843d, before any track of the test recordings existed. Two later changes are listed there. One was made after the first test site had been scored: we dropped days on which two landers recorded side by side.
- **Result:** shared velocity +0.165 m²/s² per component (0.045 to 0.250) in 2,817 pair-windows on 30 station-days. Forecast error down 7.0% (2.9 to 9.4), 474 forecasts on 21 station-days. Neighbours from another day make it 3.5% worse.
- **Beyond an old plan:** given the course of the group in the previous 1.5 h, the neighbours still add, partial r +0.183 (0.068 to 0.281). Exploratory, frozen for the remaining deployments.
- **Second place:** Bahamas 2002, predictions written before the audio was opened. Three whales 1.3 to 4.9 km apart swam within 13 degrees of each other at 1 m/s for 16 to 17 minutes (p = 0.004). One encounter, and void under the strictest rule for joining tracks.
- **Strongest rivals:** a shared destination or prey layer (open), a current (unlikely, see the page), a longer memory of the whale's own path (open).
- **Weakest point:** with pairs at least 15 degrees apart the gain is 3.6% (-2.1 to 6.8). One site gives 24 of 30 station-days.
- **Sources:** SADEON, SMONACO, SAUTEC in SOURCES.md. No audio or tracks included.
- **Replay:** `experiments/README.md#shared-course`. No manual step.

## Before requesting review

- [ ] I linked this PR and its owner in LOG.md and updated the open track. (Rows are in place. They need the PR number.)
- [ ] I added a dated entry in DISCOVERY_REVIEWS.md with this PR link. (Entry is in place. It needs the PR number.)
- [x] I checked the README discovery table and edited it only if a finding changed.
- [x] I updated the SOURCES.md use log and checked researcher credit, even for reused inputs.
- [x] I kept earlier results and linked any correction or failed theory.
- [x] I checked that no private, sensitive or unlicensed files are in the diff.


🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Vqa8tJKbwkNCjgzPtyBBMv
