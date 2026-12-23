<!-- Title: [T-2122] Slow clicks are as common with six hunting whales around as with one (421 recordings against the hours around them, frozen test) -->
Builds on #2038. Please review that one first. Until it is merged, its commits show here too.

## One claim

- **ID:** T-2122. Parent: T-2038.
- **Owner:** @abarsegov.
- **Agent:** Claude Code wrote both plans, froze each before the test seasons were scored for it, scored each once and tried to break the results. No second person has checked it.
- **Type:** two planned tests with predicted null results, and a trap for others.
- **After this PR a reader should believe:** at the entrance to the Gulf of Maine a whale does not make slow clicks more often when more others hunt nearby, and slow clicks neither draw such whales in nor drive them away within three hours. This speaks against a signal to the hunting whales nearby. Whales far away or silent are not tested.

It adds one row to the README table. The progress bar is unchanged: no listener is shown.

## Evidence

- **Plans:** `experiments/slow-audience/audience-plan.md`, commit 512187e9b, and `experiments/slow-audience/hours-plan.md`, commit c440555ba. Both made on 2022.
- **Data:** the 9,379 recordings and the slow clicks of #2038, four hydrophones on the sea floor, 2022 to 2025. No audio included.

| | 2022, plan | 2023 and 2024 to 2025, test | Rule |
| --- | --- | --- | --- |
| Odds of slow clicks for each other whale | x0.91 (0.70 to 1.15) | **x1.02 (0.87 to 1.21)**, 421 recordings | upper end below 1.25: **no audience effect** |
| Other whales 1 to 3 hours after less before | +4% (-11% to +18%) | **-3% (-13% to +9%)**, 428 hours | within 25%: **neither drawn nor driven away** |

95% intervals, whole weeks drawn. Each recording with slow clicks is set against recordings without them one or two hours away. Only whales more than 90 degrees from the caller count, so that the caller is not taken for its own audience.

- **In plain numbers:** slow clicks are in 11% of recordings with one hunting whale and in 11% of those with six or more.
- **Power:** if each whale raised the odds by a quarter, the test would have found it in 90% of trials. This was computed after the score.
- **Tried to break it:** 16,200 real rows of slow clicks planted in recordings without them, 89% found, 84 to 92% with one to six others. Loud and faint callers x0.98 and x0.99. Without any of the three largest weeks x0.96 to x1.00.
- **Weakest points:** the seasons differ, 2023 x0.90 and 2024 to 2025 x1.23 (0.90 to 1.60), and the second alone is undecided. The audience is only what the recorder hears. One place.
- **Not blind:** our page in #2038 had already shown a similar count of whales in the hours after, for all seasons. The plan about hours said otherwise. That is corrected in the plan. The audience test is not touched by this.
- **The trap:** after the *first* hour with slow clicks there seem to be 24% more whales than before, after the *last* 29% fewer. The choice of the hour makes that.
- **Sources:** S-AEONL in SOURCES.md.
- **Replay:** `experiments/README.md#slow-clicks-and-their-audience`, five minutes from the tables. No manual step.

## Before requesting review

- [x] I linked this PR and its owner in LOG.md and updated the open track.
- [x] I added a dated entry in DISCOVERY_REVIEWS.md with this PR link.
- [x] I checked the README discovery table and edited it only if a finding changed.
- [x] I updated the SOURCES.md use log and checked researcher credit, even for reused inputs.
- [x] I kept earlier results and linked any correction or failed theory.
- [x] I checked that no private, sensitive or unlicensed files are in the diff.


🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Vqa8tJKbwkNCjgzPtyBBMv
