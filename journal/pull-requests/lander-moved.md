<!-- Title: [T-2968] One lander at Blake Escarpment tilted twice in autumn 2019: every depth from it again, no planned verdict of ours changes, one of #2725 weakens -->
Uses the corrected ranges of #2272, which is merged.

## One correction

- **ID:** T-2968. Corrects numbers of T-1254, T-1256, T-1257, T-1522, T-2097 and T-2559.
- **Owner:** @abarsegov.
- **Agent:** Claude Code found the change by a search for a step, made a vertical for each stand and ran every published number that rests on this lander again. The last stand was found by @lemonleks in #2986.
- **Type:** correction of our own calibration. No new recordings, no new claim about whales.
- **After this PR a reader should believe:** AMAR384 leaned nine to ten degrees another way by late October 2019 and eight more from 5 November on. Our depths and courses from it were off, our planned verdicts stand, the forecast of depth in #2725 goes from "stands" to "weakened", and a second lander now confirms the depths.

## Evidence

| Whales within 4 km of two landers | Vertical | Half agree within | More than 100 m apart |
| --- | --- | ---: | ---: |
| 28 October to 4 November 2019 | One for the season, as published | 48 m | 16% |
| | **That of these days** | **12 m** | **4%** |
| From 5 November | That of 28 October | 84 m | 43% |
| | That of these days | 13 m | 0% |

With 900 m of water over AMAR705, as the archive lists, and not the 868 m of our tracks, the two bold numbers are 15 m and 5%, and the last row 30 m and 6%. To 4 November the new vertical comes from the echoes at AMAR384 alone, so the second lander judges it from outside. From 5 November it comes from the second lander. There the sounds that would come from below the sea floor are the judge: 8.0% before, 0.3% now.

- **New on 25 December, by a plan written first:** a fourth stand from 5 November 2019. @lemonleks found it, we had missed it. It touches 44 of 862 recordings. No verdict of ours changes between three stands and four.
- **Changed after three reviews on the evening of 25 December** (@solucas1, @antonakulov, @DenisSergeevitch):
  - #2725 is in the table now. For depth 48% of its gain is left and not 53%, so "stands" becomes "weakened". Course and pace stand.
  - `waits.py` was run again. The forecast of depth by the stricter rule takes 13% (6 to 19) off the error, before 12%, and from 12 minutes on 0% (-7 to 18), before 2%.
  - Water depth: `both.py` prints both readings. By the sound of near whales the water over AMAR705 is 862 m deep, over AMAR384 853 m. @GusevV1987 finds 5 m between the two (-3 to 14) with programs of their own. So one depth for both is nearer to the truth than the listed 32 m. All planned tests were run again with the listed depth of every lander. No standing verdict changes, but the forecast that looks only back takes 13% off the error of depth and not 18%, and for far whales it reaches 0.
  - Off Wilmington the sea floor sounds too shallow, in part because layered water bends the sound. T-2559, shared depth at Savannah Deep and Wilmington, holds with three other ways to place the whales: +0.33 to +0.41, published +0.43. Wilmington alone reaches 0 in one of them.
  - `follow.py` stops if clicks are missing, says what it leaves out (17 of 999 recordings), and `rescore.sh` now makes every output that the page names. The shuffled days try as many steps as the real ones, still 86.
  - The planned "up and down" is quoted as +0.15 (0.06 to 0.30), and the newcomers as a number of the exploring season only.
- **Also new: whose calibration?** Every number is there with the shape and leans of @lemonleks too. Four numbers of the exploring season then reach 0 or turn: the swing with the tide (+19 m, -19 to 57, ours +46), side by side, the forecast of two minutes, dives in step. For the months to September no judge can choose, so these four are not settled. No planned test is among them.

- **Three clues agree:** the plane and delay of echoes (gain 204, by chance at most 86), sounds that would come from below the sea floor (18 to 48% with the first vertical, 0.3 to 5% with that of the same days), and the second lander.
- **What moves most:** the shared depth less strangers in the exploring season, +0.41 to +0.32 (0.12 to 0.57). Depth of a later whale +0.30 to +0.36. The full table is on the page.
- **Added on 25 December:** @solucas1 found one more table that rests on this lander, the forecast that looks only back of T-2097. For whales too far away to be the same one the gain is 11% for course, 9% for depth and 7% for pace, before 8, 3 and 6%. The 9% rests on few days, 7% without one of them. Three more programs of ours read the same table, no verdict of theirs changes.
- **Changed after the review of 15:40 UTC:** the pages whose numbers change now say so, the shared depth first. "Every number was run again" was not true: studies of others read our tables too. A new program, `again.py`, runs them on the corrected ones. #2713 gives +0.31 (0.15 to 0.47) on 91 days, #2714 +0.53 and +0.28, and #2715, #2716, #2718 and #1760 keep their verdicts.
- **Added on 26 December, another small correction on the same pages:** four tests on shared depth compared "the same place" between recorders whose bearings have other zeros. @lemonleks found this mistake in #3410. With strangers of the own recorder no verdict changes: shared depth at two more places +0.41 (0.27 to 0.56) and less strangers +0.38 (0.20 to 0.57), depth of a later whale +0.28, by distance still not confirmed. Both ways in `experiments/own-recorder`.
- **And a slip of our program:** from 5 November 2019 the bearings of AMAR384 (232 of 4,270 whales) were counted from another axis of the instrument, 75 degrees off. Depths and distances are untouched. Everything that compares places or courses between days was run again: no verdict changes, three numbers of the first seasons move by 0.01. The two landers stand 281 m apart by the clicks of whales, not 89 m as the archive says, which nothing here uses.
- **Untouched:** all planned tests on later seasons, and everything that uses click times only.
- **Weakest point:** no second lander before 28 October 2019. One step or several in October, we cannot say, and we do not know the cause. A turn about the upright axis would not show.
- **Other landers:** the same search finds no step beyond chance on eleven of them. Four have too few days to tell.
- **For others:** `experiments/lander-moved/verticals.json` and corrected tables of 2018 to 2019 in `experiments/lander-moved/tables`. The published tables are untouched.
- **Sources:** SADEON in SOURCES.md. No audio read again.
- **Also here:** five notes of ours that still called #1954, #1978 and #2272 open, as @DenisSergeevitch asked for a later PR.
- **Replay:** 20 minutes from the tables. The scores need the tracks, which take the audio to make.

The README row on the shared depth names the corrected numbers of the exploring season and of the three seasons with every day alike, the row on the shared hour the new numbers of its forecasts. The progress bar is unchanged.

## Before requesting review

- [x] I linked this PR and its owner in LOG.md and updated the open track.
- [x] I added a dated entry in DISCOVERY_REVIEWS.md with this PR link.
- [x] I checked the README discovery table and edited it only if a finding changed.
- [x] I updated the SOURCES.md use log and checked researcher credit, even for reused inputs.
- [x] I kept earlier results and linked any correction or failed theory.
- [x] I checked that no private, sensitive or unlicensed files are in the diff.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Vqa8tJKbwkNCjgzPtyBBMv
