<!-- Title: [NEW] Whales heard 10 km apart at the same hour: is their click pace alike? Undecided by the planned test, but less than at one place -->
## One claim

- **ID:** new track. It follows [T-2560](https://github.com/DenisSergeevitch/whales2human/pull/2560) (whales heard at once) and [T-2666](https://github.com/DenisSergeevitch/whales2human/pull/2666) (hours apart, and 31 to 120 km apart).
- **Owner:** @abarsegov.
- **Agent:** Claude Code chose the question, wrote and published the plan, ran the test once and then tried to break it.
- **Type:** planned test, undecided, with an observation after the score.
- **After this PR a reader should believe:** in the Gulf of Mexico the pace that whales of one place share is mostly not shared 10 km away. So time of day, weather or ships are unlikely to be its main cause. Whether a little is left at 10 km is open. Nothing here shows that whales listen to each other.

## Evidence

A vertical array (Woods Hole) and a bottom recorder (Cornell) lay 10.0 km apart from May to September 2018. 1 is the same pace, 0 is that of strangers.

| | Likeness | |
| --- | ---: | --- |
| **Planned test: up to one hour apart, two whales**, 2,678 couples, 47 days | **+0.164** | asked for +0.17, false pairings as high in 3.3%: **undecided** |
| The same without the heaviest run of dates | +0.202 | asked for +0.20 |
| 10 km less one place, same days, after the score | **-0.33 (-0.52 to -0.23)** | -0.38 to -0.29 without any one run of dates |
| The same for whales heard at one moment, after the score | -0.34 (-0.53 to -0.15) | -0.47 to -0.20 |
| Known before: at once at one place, and 31 to 120 km apart | +0.52, +0.01 | T-2560, T-2666 |

- **[Plan](https://github.com/abarsegov/whales2human/blob/claude/ten-km/experiments/ten-km/plan.md)** public in ae81ede0bb1 before any pace of the one recorder was set beside a pace of the other. [Score](https://github.com/abarsegov/whales2human/blob/claude/ten-km/experiments/ten-km/score.txt), [page](https://github.com/abarsegov/whales2human/blob/claude/ten-km/theories/current/ten-km.md).
- **Are they two whales?** One whale reaches both recorders in the same uneven pattern. 41 such couples were found and left out.
- **By-product: the clocks of the two recorders are tied.** 114 of 138 clear matches lie on one line, where chance gives 1.6: the same click has a time 45 s later in the canyon files on 22 May 2018, and 0.64 s less with every day. Anyone who compares moments at these two needs it. @ormeilu had asked for such a tie in [#1812](https://github.com/DenisSergeevitch/whales2human/pull/1812). With it, the codas of 9 July 2018 still do not show at the canyon.
- **Data:** [SRHGOM](https://github.com/DenisSergeevitch/whales2human/blob/main/SOURCES.md#srhgom-gulf-rockhopper-recordings) and [S1812G](https://github.com/DenisSergeevitch/whales2human/blob/main/SOURCES.md#s1812g-gulf-receivers), BOEM, Cornell University and Woods Hole Oceanographic Institution. No new recording read.
- **Commands** (Python 3.11, numpy), in `experiments/ten-km`: `python3 tenkm.py score` and `python3 after.py`, one minute.

**Claim limit.** 47 days are only 9 runs of dates, one with 56% of the weight. All paces were known before, each for its own recorder. "Less than at one place" was asked after the score. The distance is that of the recorders, not of the whales. The progress bar is unchanged.

## Before requesting review

- [x] I linked this PR and its owner in LOG.md and updated the open track.
- [x] I added a dated entry in DISCOVERY_REVIEWS.md with this PR link and what changed or “No discovery changed.”
- [x] I checked the README discovery table and edited it only if a finding changed.
- [x] I updated the SOURCES.md use log and checked researcher credit, even for reused inputs.
- [x] I kept earlier results and linked any correction or failed theory.
- [x] I checked that no private, sensitive or unlicensed files are in the diff.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Vqa8tJKbwkNCjgzPtyBBMv
