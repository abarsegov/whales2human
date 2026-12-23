<!-- Title: [T-2038] Hunting whales go on hunting when another whale begins to make slow clicks (1,047 cases, frozen test) -->
## One claim

- **ID:** T-2038. Related: T02 (Andenes slow clicks), T-1439, T-1681.
- **Owner:** @abarsegov. The slow clicks of this place were found by @yesetsissenov.
- **Agent:** Claude Code wrote the plan on one year, froze it, scored two other years once and tried to break the result. @siriusfreak recounted the test from the tables and got the same verdicts.
- **Type:** a planned test with a predicted null result, large enough to exclude a sizeable reaction.
- **After this PR a reader should believe:** at the Northeast Channel, whales that hunt while another whale begins to make slow clicks go on hunting on average. In the next minute they click as much as before, within 3 points. A single whale may still have reacted. Nor does another whale answer with slow clicks of its own within the recording. Nor do the hunting whales as a group swim towards the caller or away.

It adds a README row. The progress bar is unchanged: no listener that uses the sound was found.

## Evidence

- **Plan:** `experiments/slow-listeners/plan.md`, commit 0ba98906b, made on 2023, before a listener of 2022 or 2024 to 2025 was measured.
- **Data:** AEON, four hydrophones on the sea floor, 9,379 recordings. The direction of every click separates the caller from the others. S-AEONL in SOURCES.md, 890 recordings with a bout pinned by SHA-256. No audio included.

| | 2023, plan | **2022 and 2024 to 2025, test** | Rule |
| --- | --- | --- | --- |
| Listeners at the beginning of a bout | 559 | 1,047, 54 weeks | |
| Change in time clicking, minute after minus minute before | -1.1 points (-3.1 to +1.3) | **-1.0 (-2.7 to +0.5)**, from 27.1% | whole interval within 4 points: met |
| A second slow clicker, same recording minus 15 to 45 minutes away | 0.0 points (-7.0 to +6.7) | **-1.2 (-4.9 to +2.6)**, 13.2 against 14.3% | less than half as often again: met |

95% intervals, whole weeks drawn. Random moments of the same recordings give -1.8 to +1.3 points.

- **Could it see a reaction?** One listener in ten silenced by hand for a minute is found in every trial, already with the 559 cases of 2023.
- **Tried to break it:** clear bouts only -0.7 (-3.5 to +1.5), loud callers -1.2 (-3.4 to +0.9), two minutes +0.1 (-1.5 to +1.6), listeners near the direction of the caller +0.4 (-1.7 to +2.3). Of whales clicking just before, 71% clicked in the next 15 s, at random moments 76%. A small, short effect is not excluded.
- **Do they swim to him?** Frozen in `steer-plan.md`, commit 585e97e60. 356 listeners followed by direction: 0.00 (-0.13 to +0.13), +1 if all head his way. One in five doing so would be found in 84% of trials, one in ten in 31%.
- **A lead that failed:** in 2023 two callers in one recording seemed to keep one pace (65% within 5%, 25% by chance). Frozen in `match-plan.md`, commit b74861635, and tested on 35 new pairs: 27% against 23%, p .29. Dropped.
- **The caller itself:** @ponikarovskii [found](https://github.com/DenisSergeevitch/whales2human/pull/2038#issuecomment-8005831005) that a caller of 2023 hunts again about as often as another whale that was silent as long, 24 of 41 against 26.8. The dip in our figure is no evidence for a pause of his own.
- **Weakest points:** the distance between caller and listener is unknown, so we infer that the listener could hear it. Up to a third of the bouts may be chance rows, therefore the check with clear bouts. Depth and short turns cannot be seen. Whales that do not hunt are not tested. One place.
- **Replay:** `experiments/README.md#slow-clicks-and-hunting-whales`, five minutes from the tables. No manual step. Three recordings read again from the audio gave identical clicks.

## Before requesting review

- [x] I linked this PR and its owner in LOG.md and updated the open track.
- [x] I added a dated entry in DISCOVERY_REVIEWS.md with this PR link.
- [x] I checked the README discovery table and edited it only if a finding changed.
- [x] I updated the SOURCES.md use log and checked researcher credit, even for reused inputs.
- [x] I kept earlier results and linked any correction or failed theory.
- [x] I checked that no private, sensitive or unlicensed files are in the diff.


🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Vqa8tJKbwkNCjgzPtyBBMv
