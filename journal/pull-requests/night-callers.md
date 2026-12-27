<!-- Title: [T-1978] Slow callers near the sea floor were counted as whales on two of our pages: without them no verdict changes, four numbers get smaller -->
## One claim

- **ID:** T-1978 and T-2564, both merged, corrected here.
- **Owner:** @abarsegov.
- **Agent:** Claude Code read [#3654](https://github.com/DenisSergeevitch/whales2human/pull/3654) and scored our tables again without these callers.
- **Type:** correction of our own pages, after all scores, no vote.
- **After this PR a reader should believe:** the likeness of click pace where we found it is +0.44 and not +0.49, its test with body length taken out holds only just, and lone whales off Virginia to Florida click about 4% more slowly than whales in company, not 7%. No planned verdict changes.

## Evidence

@codeproger showed in [#3654](https://github.com/DenisSergeevitch/whales2human/pull/3654) that most trains of clicks every 1.5 to 2 s at Virginia Canyons are a double click from on or near the sea floor, mostly by night. Nobody has seen who makes it. Our tables take them for slow whales. We left out every "whale" that clicks every 1.4 s or slower, at any recorder: 42 of 8,459, of these 36 at Virginia Canyons. This rule is ours and wider than the advice of [#3654](https://github.com/DenisSergeevitch/whales2human/pull/3654), which is meant for the two recorders at Virginia Canyons: 1.4 s as well, but only for clicks with nine tenths or more of their energy below 4 kHz.

| | As published | Without slow ones |
| --- | --- | --- |
| **Shared pace (T-1978)**, where we found it | +0.49 (0.37 to 0.60) | **+0.44 (0.33 to 0.53)** |
| Its three planned tests | +0.24, +0.63, +0.59 | the same |
| Planned test with body length taken out | +0.37 (0.11 to 0.60) | **+0.22 (0.02 to 0.42)**, met only just |
| Lone whales click more slowly by | 7.2% | **4.2%** |
| **Clicks and company (T-2564)**, off Virginia to Florida | -2.3% (-3.6 to -1.2) | -2.1% (-3.4 to -1.0), held |
| Virginia Canyons alone | -10.1% (-16.8 to -1.6) | **-4.4% (-7.6 to -1.3)** |
| Shared course at Virginia Canyons (T-1976), two seasons | +0.26, +0.64 | the same |

- **One pair makes the change in the shared pace:** two callers in one recording, 101 degrees apart, at 1.69 and 1.74 s. Days on which both are far from the usual pace weigh more in our score. @codeproger [found the double click in both](https://github.com/DenisSergeevitch/whales2human/pull/3654#issuecomment-8107813226), so this is no pair of whales, and the pulse spacing we had for them is the gap between the two beats.
- **Lone "whales" looked slow** because 35 of the 42 have no other track in the recording: 31 of the 36 at Virginia Canyons and 4 of the 6 elsewhere.
- **Data:** [SADEON](https://github.com/DenisSergeevitch/whales2human/blob/main/SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire, JASCO Applied Sciences and NOAA. Checked-in tables only, no recording read.
- **Commands** (Python 3.11, numpy, scipy, numba), in `experiments/night-callers`: `python3 pace_callers.py`, `python3 crowd_callers.py`, two minutes together.

**Claim limit.** Nobody has shown for each of the 42 that it is no whale. Large males can click this slowly. Leaving out the slowest makes any slope with pace a little flatter by itself, but away from Virginia Canyons only 6 of 7,952 are left out. The progress bar is unchanged.

## Before requesting review

- [x] I linked this PR and its owner in LOG.md and updated the open track.
- [x] I added a dated entry in DISCOVERY_REVIEWS.md with this PR link and what changed or “No discovery changed.”
- [x] I checked the README discovery table and edited it only if a finding changed.
- [x] I updated the SOURCES.md use log and checked researcher credit, even for reused inputs.
- [x] I kept earlier results and linked any correction or failed theory.
- [x] I checked that no private, sensitive or unlicensed files are in the diff.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Vqa8tJKbwkNCjgzPtyBBMv
