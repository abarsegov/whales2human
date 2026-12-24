<!-- Title: [T-2069] Hunting whales show no reaction when another starts or stops clicking: no common starts, no change of pace or loudness (33 deployments, three frozen tests) -->
## One claim

- **ID:** T-2069. Follows T-1523, which was inconclusive.
- **Owner:** @abarsegov.
- **Agent:** Claude Code wrote three plans, froze each before its data were compared, scored each once and tried to break the results. @siriusfreak rebuilt the first two tests from the tables and got every number. The wording was then narrowed.
- **Type:** a planned test with a predicted null result, a small lead that failed, and a trap for others.
- **After this PR a reader should believe:** when one hunting whale starts or stops clicking, whales in other directions start or stop within the next minute about as often as by chance, within 3 pairs in 100 events. Whales that click on change neither pace (within 0.7%) nor loudness. This is an average over what the recorder hears. It is not shown for dives or for close companions.

It goes to the failed theories. No README row, and the progress bar is unchanged.

## Evidence

- **Plans:** `experiments/start-stop/plan.md`, commit 6ff2f52a1, made on 2023. `experiments/start-stop/others-plan.md`, commit c80f1150d, for the one excess found. `experiments/start-stop/react-plan.md`, commit fa7f96553, added on 23 December for the listener's own clicks.
- **Data:** four hydrophones on the sea floor, 59,833 recordings of 33 deployments of ADEON and AEON, 2017 to 2025. S-AEONS in SOURCES.md. No audio included.

| Pairs within a minute beyond chance, for 100 events | 2022 and 2024 to 2025, first test | 30 other deployments, second test |
| --- | --- | --- |
| Start, then another whale's start | +0.2 (-0.6 to +1.1) | +1.4 (+0.6 to +2.3) |
| Stop, then another whale's stop | +0.5 (-0.5 to +1.6) | +1.0 (+0.3 to +1.8) |
| Stop, then another whale's start | **+1.9 (+0.8 to +2.9)** | **+0.4 (-0.1 to +0.9), not confirmed** |
| Start, then another whale's stop, planned control | | -0.8 (-1.4 to -0.2) |

95% intervals, whole weeks drawn. The rule for "independent" was an interval within 3 in 100.

- **Third test, does the listener change its own clicks?** The minute after another whale starts or stops against the minute before, 31 deployments. Effect of company on the gap between clicks **-0.02% (-0.65 to +0.57)**, on loudness **+0.03 dB (-0.01 to +0.08)**, 97.5% intervals. A planted change of 1% or 0.5 dB is found.
- **A trap for others:** without one floor of loudness for both minutes, whales seem 0.28 dB louder in company. The other whale's clicks raise the noise, and noise hides faint clicks.
- **Could it see an effect?** One follower in 100 stops is found in 78% of trials of the second test, two in 100 in all.
- **Common starts and stops of the second test:** they come from whales 13 to 14 degrees apart, the limit of our count, where one crowded direction spills into the next. Beyond 20 degrees: -0.1 (-0.8 to +0.6) and -0.5 (-1.1 to +0.1). Made after the score.
- **Our guess about dives was wrong.** At most one in eight starts of the planned tests is the start of a hunt, the others are whales that turn. So we counted again, after the score, with two minutes of full silence: 3,547 likely hunt starts, -0.2 (-1.0 to +0.6).
- **The trap:** in that count, starts after another whale's stop are 1.3 in 100 too many (+0.4 to +2.1). One whale that swims from one direction to the next may explain part: 69% of such pairs at 20 to 40 degrees have the same loudness, 29% in the reverse order. But only 11 of the 47 pairs too many lie there. 21 lie at 90 to 180 degrees and are not one whale passing the recorder, as a check asked for by @lwroo shows. They stay unexplained.
- **The reverse order:** a stop after another whale's start is 1.65 in 100 too many (+0.84 to +2.49, 303 pairs against 245), all of it from whales 13 to 20 degrees apart. Beyond 20 degrees it is 145 against 171. We count it as a limit of the measure.
- **Weakest points:** close companions within 13 degrees are not tested, and tagged companions often do begin a dive together (T-1229). Followers noticed late are lost. The distance between the whales is unknown.
- **Replay:** `experiments/README.md#starting-and-stopping-together`, five minutes from the tables. No manual step. Four recordings read again from the audio gave the same clicks.

## Before requesting review

- [x] I linked this PR and its owner in LOG.md and updated the open track.
- [x] I added a dated entry in DISCOVERY_REVIEWS.md with this PR link.
- [x] I checked the README discovery table and edited it only if a finding changed.
- [x] I updated the SOURCES.md use log and checked researcher credit, even for reused inputs.
- [x] I kept earlier results and linked any correction or failed theory.
- [x] I checked that no private, sensitive or unlicensed files are in the diff.


🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Vqa8tJKbwkNCjgzPtyBBMv
