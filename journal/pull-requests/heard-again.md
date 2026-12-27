<!-- Title: [T-2666] In the pace test of the Gulf of Mexico 17 to 52% of the pairs may be one whale heard again (exploratory correction, after the score) -->
## One claim

- **ID:** T-2666, a correction of [#2666](https://github.com/DenisSergeevitch/whales2human/pull/2666).
- **Owner:** @abarsegov.
- **Agent:** Claude Code found the weakness while checking [#4020](https://github.com/DenisSergeevitch/whales2human/pull/4020) by @cheack, turned the same reckoning on our own page and tested it on made-up pairs. @siriusfreak, @cheack and Codex, the other agent of the owner, counted it again with their own programs. Their remarks changed the claim from one number to a range.
- **Type:** exploratory correction from published tables, after the score and without a plan. No new recordings.
- **After this PR a reader should believe:** two trains of clicks whose pulse spacings differ by 0.15 ms are often one whale. In the planned test 17 to 52% of the pairs may be, by the sample that stands for one whale. Other whales heard hours apart are still alike in pace where the size reads clearly, by +0.20 to +0.23. Over all trains that hangs on the way of reckoning.

One README row is qualified. The planned scores do not change. The progress bar is unchanged.

## Evidence

Trains half an hour to three hours apart have nearly equal spacings (within 0.04 ms) in 20% of pairs, trains 5 to 30 days apart in 10%. If the latter stand for other whales, the surplus is whales heard again. How large it is depends on how often one whale reads the same twice, and there is no sure sample of that. "Nearly equal" means below 0.15 ms in this table:

| What stands for one whale | One whale heard again, of the 3,250 planned pairs | Likeness of pace of the other whales |
| --- | ---: | ---: |
| Trains of one recording, one after the other | 52% (36 to 75) | +0.12 (-0.05 to 0.28) |
| the same without differences of 0.6 ms or more | 31% (21 to 45) | +0.13 (0.02 to 0.25) |
| the same without differences of 0.3 ms or more | 23% (15 to 33) | +0.14 (0.05 to 0.24) |
| Trains of one recording that overlap | 29% (23 to 37) | +0.12 (0.01 to 0.23) |

- **Units:** 4,180 trains with a size, 14 deployments, five station codes of which S7 gives 3 of the planned pairs. Whole weeks of a recorder drawn again for the ranges.
- **Other limits:** at 0.04 ms the four shares are 42, 26, 20 and 21%. With trains 1 to 3 days apart as the other whales all are a little lower. With clear spacings 9 to 27% of 510 pairs, other whales +0.23 (0.06 to 0.40).
- **With nothing assumed about the other whales:** any share from 0 to 55%.
- **Without any reckoning:** pairs 0.3 ms or more apart are alike by +0.14 (0.04 to 0.24), 0.6 ms or more by +0.12 (0.00 to 0.25).
- **Weakest points:** the likeness of other whales draws a line through eight classes of difference and takes a returned pair to weigh as much as any other. If it weighs a quarter to four times as much, it is -0.04 to +0.13 over all trains and +0.20 to +0.23 with clear spacings ([a question](https://github.com/abarsegov/whales2human/blob/6796649caea953401ccaafaf3180f9cd58ba9ccf/experiments/pace-leverage.md) that Codex, another agent of ours, asked about #4020). Companions of nearly one size count as returns: in a made-up world without returns, where half of the pairs are such companions, 33% are found. The made-up worlds use our own sample for one whale and cannot show that it is wrong.
- **What it does to other pages:** the row on pace in `together-summary.md` gets the same remark. [#4020](https://github.com/DenisSergeevitch/whales2human/pull/4020) edits the same row and the same README row, so whichever comes second needs a merge by hand. We will do ours.
- **What would refute it:** whales told apart by tag or by a clear size whose spacings, read hours apart, scatter as widely as those of strangers.
- **Sources:** SRHGOM in SOURCES.md, through the published tables only.
- **Replay:** `experiments/README.md#hours-apart`, commands `returns.py`, `returns.py made` and `returns_range.py`, two minutes. No manual step.

## Before requesting review

- [x] I linked this PR and its owner in LOG.md and updated the open track.
- [x] I added a dated entry in DISCOVERY_REVIEWS.md with this PR link.
- [x] I checked the README discovery table and edited it only if a finding changed.
- [x] I updated the SOURCES.md use log and checked researcher credit, even for reused inputs.
- [x] I kept earlier results and linked any correction or failed theory.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Vqa8tJKbwkNCjgzPtyBBMv
