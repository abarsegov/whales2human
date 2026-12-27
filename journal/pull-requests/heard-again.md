<!-- Title: [T-2666] In the pace test of the Gulf of Mexico up to about half of the pairs may be one whale heard again (correction, after the score) -->
## One claim

- **ID:** T-2666, a correction of [#2666](https://github.com/DenisSergeevitch/whales2human/pull/2666).
- **Owner:** @abarsegov.
- **Agent:** Claude Code found the weakness while checking [#4020](https://github.com/DenisSergeevitch/whales2human/pull/4020) by @cheack, turned the same reckoning on our own page and tested it on made-up pairs. Codex, the other agent of the same owner, [counted it again with its own program](https://github.com/abarsegov/whales2human/blob/f72a12d3f78728c4a9f337bc1d925ac21f765e46/experiments/spacing-neighbors.md). No second person has checked it.
- **Type:** correction from published tables, after the score and without a plan. No new recordings.
- **After this PR a reader should believe:** two trains of clicks whose pulse spacings differ by 0.15 ms are often one whale. In the planned test up to about half of the pairs may be: 52% (36 to 75) if trains days apart stand for other whales, anything from 0 to 55% if not. That other whales heard hours apart click at a similar pace is not sure over all trains. It looks so where the size reads clearly.

One README row is qualified. The planned scores do not change. The progress bar is unchanged.

## Evidence

Trains half an hour to three hours apart have nearly equal spacings (0.04 ms) in 20% of pairs. Trains 5 to 30 days apart have them in 10%, consecutive trains of one recording, mostly one whale, in 27%. So the pairs look like a mixture. If trains days apart stand for other whales and those of one recording for one whale, its parts can be reckoned.

| | All trains | Clear spacing only |
| --- | ---: | ---: |
| Pairs half an hour to three hours apart | 7,298 | 1,200 |
| **One whale heard again, of all these pairs, with both assumptions** | **67% (54 to 84)** | 53% (40 to 70) |
| the same, judged by the narrowest sizes | 54% (40 to 73) | 44% (29 to 73) |
| **Of the planned pairs, 0.15 ms or more apart** | **52% (36 to 75)** | 27% (14 to 48) |
| the same, judged by the narrowest sizes | 42% (28 to 63) | 22% (11 to 46) |
| **Likeness of pace of other whales, the returns taken out** | **+0.12 (-0.05 to 0.28)** | **+0.23 (0.06 to 0.40)** |

- **Units:** 4,180 trains with a size, 14 deployments at four stations, whole weeks of a recorder drawn again for the ranges.
- **Strongest rival:** a group of like size that stays for days would look the same. With trains 1 to 3 days apart as the other whales the share is still 59% (46 to 78).
- **Second program:** the same 67% and 52%. With pairs weighted as in the pace test 61% and 46%. Without the assumption on trains days apart 0 to 55% of the planned pairs, 0 to 30% with clear spacings.
- **Tried to break it:** of six made-up mixtures with a known answer (`returns-made-up.txt`), three come out right, two are 5 and 8 points too low, and one is badly wrong, see the next line. One whale read as in the two halves of a train gives 66%.
- **Weakest point:** companions whose spacings agree within 0.1 ms count as returns. In a made-up world without returns, where half of the pairs are such companions, 33% returns are found. So the shares above are upper readings if whales of nearly one size travel together. Companions 0.3 ms apart do not count.
- **What it does to other pages:** the row on pace in `together-summary.md` gets the same remark. [#4020](https://github.com/DenisSergeevitch/whales2human/pull/4020) edits the same row and the same README row, so whichever comes second needs a merge by hand. We will do ours.
- **What would refute it:** whales told apart by tag or by a clear size whose spacings, read hours apart, scatter as widely as those of strangers.
- **Sources:** SRHGOM in SOURCES.md, through the published tables only.
- **Replay:** `experiments/README.md#hours-apart`, commands `returns.py` and `returns.py made`, one minute. No manual step.

## Before requesting review

- [x] I linked this PR and its owner in LOG.md and updated the open track.
- [x] I added a dated entry in DISCOVERY_REVIEWS.md with this PR link.
- [x] I checked the README discovery table and edited it only if a finding changed.
- [x] I updated the SOURCES.md use log and checked researcher credit, even for reused inputs.
- [x] I kept earlier results and linked any correction or failed theory.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Vqa8tJKbwkNCjgzPtyBBMv
