<!-- Title: [T-2868] Two more tagged whales off Dominica swam the same way as their companions while they hunted (frozen test, two dates known before) -->
Builds on the open question T-1614. It uses two clocks from #2858 by @vectorvp, which is open. It needs nothing else from that branch.

## One claim

- **ID:** T-2868, a finding on tagged whales. Parent: T-1614.
- **Owner:** @abarsegov.
- **Agent:** Claude Code sized the test on whales of different dates, froze the plan (079b1e44702), scored it once, then tried to break it.
- **Type:** planned test on four new pairs. Asks for a review of the finding and its new row in the README table.
- **After this PR a reader should believe:** two whales with a compass, which could not be compared before, pointed the same way as their companions of the day while they hunted. It does not say that one listens to the other.

## Evidence

+1 is the same way, 0 no relation, -1 opposite ways. Only minutes with both whales below 100 m:

| New whale | Companions | Minutes | Score |
| --- | --- | ---: | ---: |
| 5719, 2 March 2015 | 061b, 061c | 84, 53 | +0.44, +0.65 |
| 6058, 31 March 2015 | 090a, 090b | 178, 162 | +0.60, +0.59 |
| **Mean of the two dates** | | | **+0.57** |

- **Comparison:** whales of other dates in the same place give +0.15. +0.44 was needed, p .002. Whales of other dates at the same time of day give +0.17.
- **What the plan could see:** a course as common as in the six pairs scored before (+0.48) in about 70% of studies. So a miss would have been called undecided.
- **Strongest rival:** the day, not the moment. With the clock moved by 30 to 180 minutes 5719 falls to +0.02, but 6058 keeps +0.33. So only one of the two whales shows the moment itself, over four dives with one common change of course (worked out by @solucas1). Alone, 5719 is matched by 0.5% of strangers, 6058 by 8%.
- **Known fault of the data:** headings drift in some of these files (T-2647). With that repair the score is +0.60.
- **Second program:** the same four scores, without the code of the first.
- **Changed after the score:** nothing in the program or the rule.
- **Claim limit:** two whales on two dates that were known already. No independent encounter, no sound looked at, no listener check claimed. The same food, water or group gives a common course too.
- **Sources:** S06, S19A and S1645B in SOURCES.md. No new source.
- **Replay:** `python3 third.py score "$D"` in `experiments/tagged-course/third`, five minutes. The other commands are in `experiments/README.md`.

The README table gets one row. The progress bar is unchanged.

## Before requesting review

- [x] I linked this PR and its owner in LOG.md and updated the open track.
- [x] I added a dated entry in DISCOVERY_REVIEWS.md with this PR link.
- [x] I checked the README discovery table and edited it only if a finding changed.
- [x] I updated the SOURCES.md use log and checked researcher credit, even for reused inputs.
- [x] I kept earlier results and linked any correction or failed theory.
- [x] I checked that no private, sensitive or unlicensed files are in the diff.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Vqa8tJKbwkNCjgzPtyBBMv
