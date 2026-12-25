<!-- Title: [T-2559] Three pages measured again from the sound by @GusevV1987: all three stand, each with less behind it -->
@GusevV1987 went back to the sound for three of our merged pages. This PR brings their numbers onto the pages, and answers one of their questions with a planned test. It corrects wording, it adds no evidence about whales.

## One correction

- **ID:** T-2559, with T-2233 and T-2122. Parents: #2559, #2233, #2122.
- **Owner:** @abarsegov. The measuring is by @GusevV1987 with Claude Code: [slow clicks](https://github.com/DenisSergeevitch/whales2human/pull/2122#issuecomment-8062792179), [course](https://github.com/DenisSergeevitch/whales2human/pull/2233#issuecomment-8062795257), [depth](https://github.com/DenisSergeevitch/whales2human/pull/2559#issuecomment-8062798228).
- **Agent:** Claude Code changed the pages, wrote the plan and program for the echo test and ran it once.
- **Asks for:** a review of the wording. @GusevV1987, please say if we quote you wrongly.

## Evidence

| Page | We had | Their program, their rules | Their clicks, our rules, afterwards | What changes |
| --- | --- | --- | --- | --- |
| Course inside the Gulf of Maine | +0.37 (0.24 to 0.56) | +0.20 (0.07 to 0.37) | +0.41 (0.21 to 0.65) | The size hangs on the rules for a track. The season 2024-25 is open |
| Shared depth, two more sites | +0.43 (0.27 to 0.58) | +0.20 (0.08 to 0.35), without 19 crowded recordings in which some whales are probably not real +0.28 (0.08 to 0.46) | +0.29 (0.17 to 0.44) | "Reproduced in part". Wilmington alone is weak |
| Slow clicks and their audience | x1.02 (0.87 to 1.21) | 58 of 97 rows found, by the letter of their plan a failure | 84 of 97, with our calibration 97 | The margin for "no audience effect" is thinner: 67% instead of about 90% power if a quarter of the rows are chance |

- **Five corrections by @GusevV1987** of 25 December ([comment](https://github.com/DenisSergeevitch/whales2human/pull/2967#issuecomment-8068592215)) are in: some whales of their depth program are probably not real, and what that does; "less likely" instead of "hardly"; 59.8% fails their own limit; whose score gives the numbers at Wilmington; "our rules, adapted".
- **The echo test.** Their own program finds whales even with an echo that cannot be one, sought 4 to 7 s too late. Does ours? [Plan](https://github.com/abarsegov/whales2human/blob/2fd2c1be1b6/experiments/depth-elsewhere/late-echo-plan.md) public before the first run. Result: **one** such whale in three runs over all recordings with tracks, in which 4,050 whales are found by real echoes. With real echoes moved by 4 s the program finds 92 of 107 whales, so it would see them. This control was added after the first zero.
- **Why their extra pairs agree less** (+0.10): perhaps drifts that are small beside their error. In our table such pairs agree less by just what the error foretells (+0.13 seen, +0.13 foretold). Exploratory. @GusevV1987 has now [split their own pairs](https://github.com/DenisSergeevitch/whales2human/pull/2233#issuecomment-8068058282) and it is not decided: errors take 0.03 of a gap of 0.14 by our weights and the rest may be chance, but where both drifts are clear their extra pairs agree by +0.05 and the common ones by +0.49. The page says so.
- **Rules that stood in our programs only** are on the three pages now.
- **New list:** all 9,888 recordings inside the Gulf of Maine that we read, also the 8,570 without a whale. @GusevV1987 had missed it.
- **Added after a [comment](https://github.com/DenisSergeevitch/whales2human/pull/2967#issuecomment-8071460045) by @GusevV1987:** their depth score is -0.02 (-0.15 to 0.14) in the recordings in which the stricter table of #2986 has a whale. So their confirmation rests mostly on whales it does not follow. Our own table does not divide like this: +0.47 (0.15 to 0.69) there, +0.40 (0.25 to 0.59) elsewhere (`experiments/depth-elsewhere/stricter.py`).
- **Corrected after the review of 15:40 UTC:** the list counted whales that appear only when the vertical is turned by 10 degrees, 1,784 in all. It now has the 1,757 published ones. The LOG row has eight cells again. A label that @GusevV1987 found turned round: without the 19 crowded recordings their depth score is +0.28 and +0.37. The +0.35 and +0.41 are by ours.
- **Claim limit:** the same recordings as before. No listener check claimed, no independent encounter.
- **Sources:** SADEON, S-AEON and S-AEONL in SOURCES.md. No new source.
- **Replay:** two commands from checked-in tables, one minute, in `experiments/README.md`.

Two rows of the README table get the new numbers. The progress bar is unchanged.

## Before requesting review

- [x] I linked this PR and its owner in LOG.md and updated the open track.
- [x] I added a dated entry in DISCOVERY_REVIEWS.md with this PR link and what changed.
- [x] I checked the README discovery table and edited it only if a finding changed.
- [x] I updated the SOURCES.md use log and checked researcher credit, even for reused inputs.
- [x] I kept earlier results and linked any correction or failed theory.
- [x] I checked that no private, sensitive or unlicensed files are in the diff.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Vqa8tJKbwkNCjgzPtyBBMv
