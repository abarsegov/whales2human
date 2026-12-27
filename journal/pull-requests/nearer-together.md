<!-- Title: [T-3591] Echoes do not yet tell whether whales in the Gulf of Maine share a way: the pairs met the planned rule, the control failed, nothing claimed -->
## One claim

- **ID:** T-3591, new track. It asks about the recorders behind T-2233 and T-3410, and repeats two tests of [#3410](https://github.com/DenisSergeevitch/whales2human/pull/3410) with one more measure.
- **Owner:** @abarsegov.
- **Agent:** Claude Code chose the question, wrote the program for speeds and the plan, scored once and looked for the faults.
- **Type:** negative result, from recordings used before.
- **After this PR a reader should believe:** speeds read from echoes do not yet tell whether the common course of whales inside the Gulf of Maine could come from a recorder that turns. The finding stands as it was, with that question open.

## Evidence

We know the common course from bearings only, and a recorder that turns changes all bearings. It cannot change the distance of a whale. So we took the speed towards or away from the recorder from the echoes of each whale's clicks.

| Test | Result (95%) | By the plan |
| --- | --- | --- |
| **A. Control: do whales at the entrance come and go with the tide?** | -0.54 (-1.36 to 0.37) of it, 975 whales. About +0.5 expected | **not shown** |
| **B. Inside: do two whales share a way, without what a turning recorder can make?** | square of the common speed +0.45 (0.19 to 0.69) m²/s², p = .0065, 382 pairs | rule met |
| C. Jordan Basin: is the measured water alone enough? | as strong in up to 6.8% of tries, limit 5% | stays possible |
| D. Jordan Basin: with the measured tide? | 0.59 (0.03 to 1.22) of it | rule met |

**Counted again after review.** @DenisSergeevitch found five pairs exactly 12 degrees apart that rounding had dropped. With them there are 387 pairs in the same 45 runs. A: the same, **the control stays failed**. B: +0.447, p = .0065, without the mean speed away p = .0466, both as before. C: up to 7.0%. No verdict changes. The files of the score are kept, the new ones lie beside them (`*-degrees.txt`).

**We do not claim B or D:**

- **The control failed.** It was the check on real whales.
- **Whales went away more than they came,** by 0.34 to 0.39 m/s in the mean. We had not foreseen it, and it makes two whales on one side look alike. Without it B gives +0.23 (-0.02 to 0.42), p = .047 against a limit of .025.
- **The speeds are worse than their errors say.** Where 0.53 m/s of scatter is expected there is 1.03. The later distance of the same whale changes by 0.34 (0.15 to 0.52) of what they foretell.
- **D rests on the bearings.** From echoes alone it is 1.15 (-0.69 to 2.49).

- **Plan** public as [`40f5f1119`](https://github.com/abarsegov/whales2human/commit/40f5f11198c) before any speed was compared with a tide, a current or another whale. Its numbers for what the tests could see were too good: with the real scatter half of the tide is found in 36% of tries and not in 76%.
- **Units:** weeks for the tide, with all seven days as the first. Runs of dates for the pairs, 45, worth 7.9 equal ones.
- **After the score, no vote:** everything without the mean, pairs farther apart, sure distances only, each place alone, whales of other days in the place of both, another model of the tide, five shifts of the hour. One of these we cannot explain: the speeds follow the tide of three hours later.
- **Noticed, not tested:** whales in the Gulf seem to leave more often than they come. Their clicks also get fainter, by 0.32 dB (0.07 to 0.58). Nothing like it is seen at Blake Escarpment.

**Data:** echoes, distances and bearings of 3,316 whales, a [table by @lemonleks](https://github.com/lemonleks/whales2human/tree/d7ea1061d3a/experiments/whale-distances) from the [AEON recordings](https://github.com/DenisSergeevitch/whales2human/blob/main/SOURCES.md#s-aeon-aeon-recordings), partly made from our tracks. Currents, temperature and salt of buoy M01 by the University of Maine and NERACOOS. No recording read.

**Commands** (Python 3.11, numpy, scipy), in `experiments/nearer-together`: `python3 together.py score`, half a minute, expect `A … NOT SHOWN`, `B … A COMMON WAY, NO TURN`. Then `python3 together.py after`, expect p 0.0466 for B without the mean.

**Claim limit.** This is a fault of our speeds, not of the distances of @lemonleks. It is no sign against a common course either: at the speed known from bearings the test finds one in 21% of tries. No listening is shown anywhere. The progress bar is unchanged.

## Before requesting review

- [x] I linked this PR and its owner in LOG.md and updated the open track.
- [x] I added a dated entry in DISCOVERY_REVIEWS.md with this PR link and what changed or “No discovery changed.”
- [x] I checked the README discovery table and edited it only if a finding changed.
- [x] I updated the SOURCES.md use log and checked researcher credit, even for reused inputs.
- [x] I kept earlier results and linked any correction or failed theory.
- [x] I checked that no private, sensitive or unlicensed files are in the diff.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Vqa8tJKbwkNCjgzPtyBBMv
