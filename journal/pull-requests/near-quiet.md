<!-- Title: [T-2859] Fewer slow clicks beside another hunting whale: held by the planned rule inside the Gulf of Maine, undecided once only sure sperm whales count -->
Tests a lead of #2803 by @1nkfox, which is open. It needs nothing from that branch.

## One claim

- **ID:** T-2859, an open question.
- **Owner:** @abarsegov. The question is @1nkfox's.
- **Agent:** Claude Code froze the plan (494f2098bfd), scored it once, then looked for what could make the result without any whale holding back.
- **Type:** planned test with a check after the score that weakens it.
- **After this PR a reader should believe:** the lead of #2803 is still open. Inside the Gulf the planned rule was met, but four of five of the "whales" it counted have no steady beat.

## Evidence

Slow clicks of a hunting whale for each other whale less than 30 degrees from its direction, whales of one day compared:

| | Effect | Calls |
| --- | --- | ---: |
| **Inside the Gulf, 13 recorders, planned** | **x0.60 (0.39 to 0.90)**, p .026 | 83 in 52 weeks |
| Without the recorder with most calls | x0.75 (0.34 to 1.34) | 47 |
| **Only directions with a steady beat, after the score** | **x0.74 (0.30 to 1.42)** | 41 |
| Entrance, where the lead was found, steady beat only | x0.48 (0.30 to 0.70) | 103 |

- **Strongest rival, found after the score:** 21% of the directions inside the Gulf have the beat of a hunting sperm whale, 80% at the entrance, and the crowded ones have it least. If neighbours did nothing and only directions with a beat called, our rule would give x0.88 and say "held" in 8% of studies.
- **Not the reason:** slow clicks lost beside others. Of 19,200 rows put in, 84 to 90% come back, with or without neighbours.
- **What the plan could see:** x0.54 in 79% of studies, x0.70 in 39%, a false "held" in 3 to 4%.
- **Changed after the score:** nothing in the program or the tables. Two place names in the plan were wrong and are corrected in a note below it.
- **Holding back, or other whales?** At the entrance one whale compared with itself gives x0.54 (0.25 to 0.92). If nobody held back, x0.55 or less would come in 13% of studies. Exploratory, it leans and does not decide.
- **Claim limit:** both sounds are counted in the same recording, so this is no forecast. A neighbour 20 minutes earlier tells nothing, x0.96 (0.60 to 1.45). No listener check is claimed.
- **Sources:** S-AEONL in SOURCES.md, University of New Hampshire and JASCO, kept by NOAA. 16,575 recordings, with sizes and MD5.
- **Replay:** `python3 near.py score` and `python3 after.py` in `experiments/near-quiet`, without the audio.

The README table and the progress bar are unchanged.

## Before requesting review

- [x] I linked this PR and its owner in LOG.md and updated the open track.
- [x] I added a dated entry in DISCOVERY_REVIEWS.md with this PR link.
- [x] I checked the README discovery table and edited it only if a finding changed.
- [x] I updated the SOURCES.md use log and checked researcher credit, even for reused inputs.
- [x] I kept earlier results and linked any correction or failed theory.
- [x] I checked that no private, sensitive or unlicensed files are in the diff.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Vqa8tJKbwkNCjgzPtyBBMv
