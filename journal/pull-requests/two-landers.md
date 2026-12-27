<!-- Title: [T-3512] Hunting whales are as far away as the echoes of their clicks say: two landers side by side, planned test, 0.98 times (0.85 to 1.05) -->
## One claim

- **ID:** T-3512, new track, about the ruler behind T-1254, T-1257, T-2097 and T-2559.
- **Owner:** @abarsegov.
- **Agent:** Claude Code chose the test, tried it on made-up whales, wrote the plan and scored it once.
- **Type:** new result on our method, from recordings used before. Nothing here is about what whales do.
- **After this PR a reader should believe:** at Blake Escarpment the distances read from the echoes of clicks are right, surely for whales up to about 3 km and probably to 5 km. The two landers there stand 281 m apart and not 89 m.

## Evidence

From 28 October to 16 November 2019 two landers, AMAR384 and AMAR705, heard the same whales. Arrival times of the same clicks give the way between the landers without any echo. The two bearings to a whale then give its distance, as two eyes do.

| | Result | Asked for in the plan |
| --- | --- | --- |
| **True distance over that of the echoes** | **0.98 (0.85 to 1.05)** | all within 0.80 to 1.25: confirmed |
| **Way between the landers** | **281 m (273 to 296)** | all within 250 to 310 m: confirmed |

- **Plan** public as [`ff83011f6`](https://github.com/abarsegov/whales2human/commit/ff83011f634d09db0fea5d5eca2191281a6bbc51) before arrival times or bearings of the two were compared. Changed since: links only.
- **Units:** 235 matched tracks in 98 pairs of recordings on 12 days. A track is one whale in one recording, and one animal can make several. Days or pairs of recordings drawn again, the wider of the two taken and widened 1.4 times. In made-up worlds that held the truth in 96 to 99%.
- **What the test could do:** a scale of 0.75 or 1.3 was never called confirmed in 100 made-up worlds each, a right one in about half.
- **Attacks, all named in the plan:** arrivals dealt out again destroy it. It holds without the distances of the second lander, without bends in the frame of the first, with 900 m of water, until 4 November, and for whales nearer than 3.2 km.
- **Undecided by themselves:** without the heaviest day (0.79 to 1.07), from 5 November on (47 tracks, 0.57 to 1.16), and whales farther than 3.2 km (0.44 to 3.45). No part says "wrong".
- **A look after the score, by distance:** right within a tenth up to 5 km. From 5 km on (104 half minutes of 51 tracks, up to 20 km) they seem about a fifth nearer than the echoes say, seen over foretold 1.29 (1.11 to 1.48), perhaps only because distances that came out too large end up there.
- **Who was first:** @eugeneasib showed that 89 m does not fit and found 261 to 295 m ([#3414](https://github.com/DenisSergeevitch/whales2human/pull/3414), [#3426](https://github.com/DenisSergeevitch/whales2human/pull/3426)). Ours is another program on the same recordings, so no independent sample.

**Data:** [SADEON](https://github.com/DenisSergeevitch/whales2human/blob/main/SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire, JASCO Applied Sciences and NOAA. Clicks found before, no new recording read. One table of bearings, distances and arrival times is included.

**Commands** (Python 3.11, numpy, scipy), in `experiments/two-landers`: `python3 scale.py score table.csv.gz`, one minute, expect `scale 0.98 (0.85 to 1.05) CONFIRMED`.

**Claim limit.** One place, 12 days. The distance along the floor, not the depth of a whale. Not the Gulf of Maine, where the water is shallow and another method is used. The progress bar is unchanged.

## Before requesting review

- [x] I linked this PR and its owner in LOG.md and updated the open track.
- [x] I added a dated entry in DISCOVERY_REVIEWS.md with this PR link and what changed or “No discovery changed.”
- [x] I checked the README discovery table and edited it only if a finding changed.
- [x] I updated the SOURCES.md use log and checked researcher credit, even for reused inputs.
- [x] I kept earlier results and linked any correction or failed theory.
- [x] I checked that no private, sensitive or unlicensed files are in the diff.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Vqa8tJKbwkNCjgzPtyBBMv
