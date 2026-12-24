<!-- Title: [T-1979] Off California whales heard together click at a similar pace -->
## One claim

- **ID:** T-1979. Related: T-1429, T-1507.
- **Owner:** @abarsegov
- **Agent:** Claude Code wrote the plan and the programs, scored the test once and tried to break the result. @siriusfreak recounted every number from the tables. Page and row were then reordered and narrowed.
- **Type:** planned test in a second ocean, on recordings whose paces nobody had compared. It adds a row to the README table.
- **After this PR a reader should believe:** sperm whales heard together off California click at a similar pace. Much of it seems to be the kind of company: many small whales click fast, a few whales, often larger, click slowly. Whales of other recordings within about 1.5 hours are nearly as alike, so nothing shows that the moment matters. Later the same day no likeness is seen.

The progress bar is unchanged, because this is a shared situation and no evidence that one whale listens to another.

## Evidence

- **Prediction:** the clicks of one whale tell how fast another whale heard with it will click, beyond what its own body length tells.
- **Plan:** `experiments/pacific-pace/plan.md`, commit 6f51f150c, before a held-out pace or pulse spacing was seen. Commit 61538f590 corrects one count of files in it, also before the score.
- **Unit:** a whale is a line of clicks with a slowly changing delay between two hydrophones. A pair is two whales in one file of two minutes. The interval is drawn over whole encounters.

| Rule | 874 recordings kept aside | |
| --- | --- | --- |
| Whales heard together share a pace | **+0.53** (0.32 to 0.74), 1,762 pairs, 21 days, 10 encounters | met |
| Neighbours tell something beyond measured length | weight +0.42 (0.14 to 0.56), 220 whales | met |
| Longer whales click more slowly | weight +0.36 (0.21 to 0.67), 220 whales | met |

1 means equal pace, 0 as different as whales of other encounters (+0.04).

- **Strongest objection, seen after the score:** with the number of whales in the recording taken out, +0.20 (-0.13 to 0.49) is left. Between two small whales the likeness is not certain either, +0.12 (-0.14 to 0.32). The page and the README row say so.
- **Same recording against another recording of that day**, with the same least difference in delay: +0.07 (-0.09 to 0.22) at 0.3 ms, +0.15 (0.00 to 0.28) at 1 ms. Not certain, and too weak to exclude a small part. 6,896 of the 7,350 pairs of different recordings are at most 1.5 hours apart. The other 454 give +0.05 (-0.37 to 0.55). From 6 to 24 hours apart: -0.32 (-0.57 to -0.08).
- **In the western Atlantic** (#1978, still open) the main planned test of a common pace was not confirmed, +0.24 (-0.17 to 0.60). Two others were.
- **Rule 2 rests on two crowded encounters.** Without them +0.29 (-0.05 to 0.48). Rule 1 stays, +0.46 (0.16 to 0.69).
- **Size is not ruled out.** If 40% of the spread in measured length were error, the neighbours would add nothing certain. The plan says we then may not rule size out.
- **Tried to break it:** shuffled delays give 47 whales instead of 652. Ten pairs are one whale and its drifting echo, without them +0.51. Leaving out any one encounter gives +0.44 to +0.60.
- **Independence:** detections less than 24 h and 200 km apart are one encounter, as in T-1507. Two encounters hold 1,617 of the 1,762 pairs. A day counts by its pairs only up to five. Large males are only 12 whales.
- **Sources:** S285P, S279A and S285A in SOURCES.md. No audio included.
- **Replay:** `experiments/README.md#click-pace-off-california`, three minutes from the tables. `whale-clicks.csv` holds the click times of every whale. No manual step.

## Before requesting review

- [x] I linked this PR and its owner in LOG.md and updated the open track.
- [x] I added a dated entry in DISCOVERY_REVIEWS.md with this PR link.
- [x] I checked the README discovery table and edited it only if a finding changed.
- [x] I updated the SOURCES.md use log and checked researcher credit, even for reused inputs.
- [x] I kept earlier results and linked any correction or failed theory.
- [x] I checked that no private, sensitive or unlicensed files are in the diff.


🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Vqa8tJKbwkNCjgzPtyBBMv
