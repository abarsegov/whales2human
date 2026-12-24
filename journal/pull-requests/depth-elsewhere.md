<!-- Title: [T-2559] Whales that hunt at the same time share a depth at two more places (planned test, 344 pairs, held) -->
Stands alone. It carries #1257 to two new places.

## One claim

- **ID:** T-2559. Parent: T-1257.
- **Owner:** @abarsegov.
- **Agent:** Claude Code froze the plan, showed beforehand that the numbers are enough, scored it once and tried to break it. No second person has checked it.
- **Type:** planned test of a known finding at other places. The recordings had served other questions, but whales of one recording were never compared in depth off Wilmington, and only over 33 pair-minutes at Savannah Deep.
- **After this PR a reader should believe:** two sperm whales that hunt at the same time hunt at similar depths at three places, not at one. From one whale's clicks one can say something about the depth of another.

The finding gets a README row of its own. The progress bar is unchanged, because this shows a shared situation and no listening.

## Evidence

- **Plan:** `experiments/depth-elsewhere/plan.md`, commit 5826cfb4e.

| Two whales of one recording | Correlation of depths, 95% | Pairs, days |
| --- | --- | --- |
| **Savannah Deep and Wilmington, planned** | **+0.43 (0.27 to 0.58)** | 344 on 45 |
| **Less other whales at the same spot, planned** | **+0.37 (0.18 to 0.54)** | 318 on 43 |
| Blake Escarpment, same measure | +0.44 (0.38 to 0.52) | 4,621 on 88 |
| Whales of other days | -0.01 (-0.02 to 0.00) | |

- **Is it that whales of one size keep company?** Asked after the score, at Blake Escarpment: the depth of another whale takes 30% (14 to 44) off the squared error of a whale's depth, its own size 4% (-3 to 10). Whales of different size share the depth as well as whales of one size. The new places have too few pairs with both sizes.
- **Would chance pass?** Whales of different days put side by side pass in 1 to 2% of draws. Whales of Blake Escarpment cut down to these numbers always pass.
- **Tried to break it:** the slope of the sea floor (second row), the heaviest days (+0.47 without three), one whale counted twice (pairs that click at the same time are surely two: +0.43, 0.25 to 0.60, 123 pairs), bent sound (+0.47 nearer than 2 km), bad echoes left in (+0.34).
- **Seen before:** whales of both places were in the pooled count of #2097, some 12 to 14% of its weight beside Blake Escarpment. They were never scored by themselves. The plan had left this out and now carries a note.
- **Weakest point:** Wilmington in 2019 to 2020 shows nothing by itself, +0.08 (-0.21 to 0.23). The seasons before carry the result there.
- **A forecast built on it failed its own planned test** (plan 93fe0f783, `theories/failed/newcomer-depth.md`): the depth of whales that hunt already does not surely foretell where the next one on its way down stops. Slope +0.17 (-0.11 to 0.51) on 143 newcomers, after +0.50 (0.21 to 0.69) in the first seasons. One day gave almost half of that test.
- **That it fades with distance was not confirmed either** (plan f33e3e041, `theories/failed/depth-by-distance.md`). Pairs under 2 km less pairs over 3 km: +0.47 (0.32 to 0.63) in the seasons looked at first, +0.13 (-0.03 to 0.55) in the planned test on all others. Two days gave 349 of its 385 far pairs, and on them whales more than 3 km apart were as alike as near ones.
- **Not shown:** that a whale attends to another. One layer of food would do the same. As a forecast in time it is not certain here, 11% of the squared error (-9 to 29%).
- **What would refute it:** a new season at these places with a correlation below +0.1, bounds below +0.25.
- **Sources:** SADEON in SOURCES.md, nothing new read. Tracks went through the check of echoes in #2272.
- **Replay:** `experiments/README.md#the-common-depth-at-other-places`, `#the-shared-depth-by-distance` and `#the-stop-of-a-newcomer`, five minutes from the published tables. No manual step.

## Before requesting review

- [x] I linked this PR and its owner in LOG.md and updated the open track.
- [x] I added a dated entry in DISCOVERY_REVIEWS.md with this PR link.
- [x] I checked the README discovery table and edited it only if a finding changed.
- [x] I updated the SOURCES.md use log and checked researcher credit, even for reused inputs.
- [x] I kept earlier results and linked any correction or failed theory.
- [x] I checked that no private, sensitive or unlicensed files are in the diff.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Vqa8tJKbwkNCjgzPtyBBMv
