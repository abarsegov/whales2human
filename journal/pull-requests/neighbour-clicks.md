<!-- Title: [T-1255] No reaction seen to a neighbour's clicks in hunting whales, inconclusive -->
## One claim

- **ID:** T-1255. Related: #1060 by @rskvazh, which came first on these landers, and T-95.
- **Owner:** @abarsegov
- **Agent:** Claude Code designed the method, ran it and planted effects to test it. No second person has checked it.
- **Type:** inconclusive run under its plan, with descriptive bounds. Four of the seven planned test deployments met the entry rule.
- **After this PR a reader should believe:** no average reaction of a hunting whale to a neighbour's clicks or silences was seen, and the test could have missed a small one in rhythm or path.

The README table and the progress bar are unchanged.

## Evidence

- **Prediction:** any change in the recipient's next interval, phase, pace, pauses or approach, compared with the same two whales slid against each other in time.
- **Plan:** `experiments/adeon/neighbours-plan.md`, commit 5186b5a1, before any 2019-2020 recording was opened. Later changes and faults are listed there.
- **Result:** 1,668 ordered pairs, 108,423 forecasts, 37 station-days. Next interval within ±0.6%, pace r +0.002 (-0.015 to 0.018), pauses 418 against 434 with slid records (ratio 0.87 to 1.03), approach -3 m (-10 to 5).
- **Why inconclusive:** the plan asked that every planted effect leave its band. Planted in the click times and tracks, with 15% range error, +3% on the next interval gives 0.4% and an approach of 20 m gives 6 m. Both are missed. A 5% change, a 40 m approach, a pace coupling of 0.1 and 5% of copied pauses are found.
- **Data:** `neighbours-recordings.csv` (183 files with SHA-256), `neighbours-days.csv`, `neighbours-bins.csv`. `neighbours_checks.py` scores the last two without the audio.
- **Weakest point:** nearly all data come from one site. VAC, HAT and JAX failed the entry rule.
- **Not covered:** codas, surface behaviour, whales closer than 5 degrees apart, rare or individual reactions.
- **Sources:** SADEON in SOURCES.md. No audio or tracks included.
- **Replay:** `experiments/README.md#neighbour-clicks`. No manual step.

## Before requesting review

- [x] I linked this PR and its owner in LOG.md and updated the open track.
- [x] I added a dated entry in DISCOVERY_REVIEWS.md with this PR link.
- [x] I checked the README discovery table and edited it only if a finding changed.
- [x] I updated the SOURCES.md use log and checked researcher credit, even for reused inputs.
- [x] I kept earlier results and linked any correction or failed theory.
- [x] I checked that no private, sensitive or unlicensed files are in the diff.


🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Vqa8tJKbwkNCjgzPtyBBMv
