<!-- Title: [T-2968] One lander at Blake Escarpment tilted in autumn 2019: every depth from it again, no planned verdict changes -->
Uses the corrected ranges of #2272, which is merged.

## One correction

- **ID:** T-2968. Corrects numbers of T-1254, T-1256, T-1257, T-1522, T-2097 and T-2559.
- **Owner:** @abarsegov.
- **Agent:** Claude Code found the change by a search for a step, made three verticals and ran every published number that rests on this lander again.
- **Type:** correction of our own calibration. No new recordings, no new claim about whales.
- **After this PR a reader should believe:** AMAR384 leaned about nine degrees another way from autumn 2019 on. Our depths and courses from it were off, the planned verdicts stand, and a second lander now confirms the depths.

## Evidence

| Whales within 4 km of two landers, 28 October to 16 November 2019 | Half agree within | More than 100 m apart |
| --- | ---: | ---: |
| One vertical for the season, as published | 50 m | 18% |
| **The vertical of these weeks** | **12 m** | **6%** |

The new vertical comes from the echoes at AMAR384 alone, so the second lander judges it from outside.

- **Three clues agree:** the plane and delay of echoes (gain 204, by chance at most 86), sounds that would come from below the sea floor (24 to 30% before, 4 to 5% after), and the second lander.
- **What moves most:** the shared depth less strangers in the exploring season, +0.41 to +0.29 (0.10 to 0.51). Depth of a later whale +0.30 to +0.36. The full table is on the page.
- **Added on 25 December:** @solucas1 found one more table that rests on this lander, the forecast that looks only back of T-2097. For whales too far away to be the same one the gain is 12% for course, 8% for depth and 7% for pace, before 8, 3 and 6%. The 8% rests on few days, 5% without one of them. Three more programs read the same table, no verdict of theirs changes.
- **Changed after the review of 15:40 UTC:** the seven pages whose numbers change now say so, the shared depth first. "Every number was run again" was not true: studies of others read our tables too. A new program, `again.py`, runs them on the corrected ones. #2713 gives +0.30 (0.14 to 0.46) on 90 days, #2714 +0.58 and +0.33, and #2715, #2716, #2718 and #1760 keep their verdicts. **One thing gets weaker:** the shared depth of 2018-2019 by itself, widened for heavy days as in #2716, only just clears 0 (0.00 to 0.63).
- **Untouched:** all planned tests on later seasons, and everything that uses click times only.
- **Weakest point:** one step or several in October, we cannot say, and we do not know the cause. A turn about the upright axis would not show.
- **Other landers:** the same search finds no step beyond chance on eleven of them. Four have too few days to tell.
- **For others:** `experiments/lander-moved/verticals.json` and corrected tables of 2018 to 2019 in `experiments/lander-moved/tables`. The published tables are untouched.
- **Sources:** SADEON in SOURCES.md. No audio read again.
- **Also here:** five notes of ours that still called #1954, #1978 and #2272 open, as @DenisSergeevitch asked for a later PR.
- **Replay:** five minutes from the tables. The scores need the tracks, which take the audio to make.

The README row on the shared depth names the corrected numbers of the exploring season and of the three seasons with every day alike, the row on the shared hour the three new numbers. The progress bar is unchanged.

## Before requesting review

- [x] I linked this PR and its owner in LOG.md and updated the open track.
- [x] I added a dated entry in DISCOVERY_REVIEWS.md with this PR link.
- [x] I checked the README discovery table and edited it only if a finding changed.
- [x] I updated the SOURCES.md use log and checked researcher credit, even for reused inputs.
- [x] I kept earlier results and linked any correction or failed theory.
- [x] I checked that no private, sensitive or unlicensed files are in the diff.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Vqa8tJKbwkNCjgzPtyBBMv
