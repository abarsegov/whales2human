<!-- Title: [T-2558] Sperm whales are not shown to leave the surface together (1,002 whales on their way down, frozen test, a habit of 15% excluded, 10% at the limit) -->
Stands alone. It narrows what #1523 left open.

## One claim

- **ID:** T-2558. Parent: T-1523.
- **Owner:** @abarsegov.
- **Agent:** Claude Code froze the plan, checked its power with the answer hidden, scored it once and tried to break it. @DenisSergeevitch and @siriusfreak recomputed the score from the published table. Nobody has rebuilt the tracks from the audio.
- **Type:** planned test, a failed prediction. T-1523 had used the same recordings with its own starts, so the whales are not new. The measure is.
- **After this PR a reader should believe:** off the US east coast there is no sign that a sperm whale's dive brings other whales in earshot of the recorder down with it. A habit of 15 whales in 100 to have a follower within three minutes is excluded. 10 in 100 is excluded by the planned rule, but not without eight dates that the plan had seen through a second recorder. 5 in 100 is open.

No finding in the README table changes. One open theory is corrected, see below. The progress bar is unchanged.

## Evidence

- **Plan:** `experiments/dive-step/plan.md`, commit 1be807f59.
- **What is new:** #1523 took the first loud click for the start of a dive and was late in four cases of ten. A whale on its way down gives its depth with every surface echo. A line through these depths goes back to depth 0, and there is the moment it left, also if that was before the recording began. That gives 379 pairs instead of 36.

| Planned, scored once | Pairs within 3 min | Chance | For 100 whales, 95% | By the rule |
| --- | ---: | ---: | ---: | --- |
| All | 136 | 160.0 | **-2.4 (-6.7 to +2.5)** | **no habit of 10% or more** |
| Without the eight shared dates, asked in review | 97 | 118.6 | **-2.6 (-7.2 to +3.3)** | **15% excluded, 10% open** (it would add 3.4) |

1,002 whales on 166 days, 379 pairs on 50 days. Whole days are drawn. Chance comes from the pairs 3 to 20 minutes apart in the same recordings.

- **Would it have been seen?** We laid real whales into other recordings, up to three minutes behind a whale there. The plan used one 16 kHz recorder, where 43% were noticed. After review 2,000 were laid into each of four: 57% and 40% are noticed at 8 kHz, 47% and 49% at 16 kHz. With the losses of each kind a habit of 10% adds 3.5 to the score, one of 15% 5.2.
- **By kind of recorder:** 8 kHz alone -5.9 (-10.6 to +2.2), 10% excluded. 16 kHz alone +1.0 (-3.5 to +6.3), 20% excluded, 15% open. The exclusion rests on the 8 kHz half.
- **A fault of the plan:** the development recorder and one of the test stood at BLE together on eight dates, 28 October to 6 November 2019, with 165 whales and 99 pairs of the test. The plan did not say so.
- **The same fault in a merged page, corrected here:** the tide and the hunting depth (#1977, `theories/current/tide-depth.md`) took its phase from the same development recorder. As planned +30 m (3 to 57), without the shared dates +22 m (-6 to 50). It no longer counts as passed. All other plans of ours with both recorders were compared date by date: following into a dive (#1523) and the starts and stops (#2069) shared some and do not change, the rest share none.
- **Tried to break it:** the program finds 83% of whales that leave together with another and 84% of those that do not, so chance is not set too high. On two 8 kHz recorders 81% and 76%, 82% and 81%. Other windows, whales less than 1 km apart, best-known moments, any day left out: the ratio to chance stays between 0.64 and 1.08, every interval holds 1.
- **Weakest point:** with every day alike the ratio is 1.47 (0.92 to 2.33), because on days with one or two pairs 18 of 31 are within three minutes. The development season shows the opposite, 5 of 15. We found this after the score.
- **Not in this test:** companions less than 8 degrees apart as seen from the recorder, some 280 m at 2 km. Delays of more than three minutes. 93% of the pairs come from one place.
- **What would refute it:** new days on which 15 whales in 100 or more have a follower within three minutes.
- **Sources:** SADEON in SOURCES.md, nothing new read.
- **Replay:** `experiments/README.md#diving-in-step`, fifteen minutes from the published tables. No manual step.

## Before requesting review

- [x] I linked this PR and its owner in LOG.md and updated the open track.
- [x] I added a dated entry in DISCOVERY_REVIEWS.md with this PR link.
- [x] I checked the README discovery table and edited it only if a finding changed.
- [x] I updated the SOURCES.md use log and checked researcher credit, even for reused inputs.
- [x] I kept earlier results and linked any correction or failed theory.
- [x] I checked that no private, sensitive or unlicensed files are in the diff.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Vqa8tJKbwkNCjgzPtyBBMv
