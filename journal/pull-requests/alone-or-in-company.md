<!-- Title: [T-2389] On average a hunting whale clicks the same whether or not another whale hunts beside it (274 appearances of males against themselves, frozen test, 8% and 2 dB excluded) -->
Its parents #2310 and #2388 are merged, and `main` is merged in. This PR stands alone now.

## One claim

- **ID:** T-2389. Parents: T-2310, T-1979.
- **Owner:** @abarsegov.
- **Agent:** Claude Code froze the plan, checked its power with the answer hidden, scored it once and tried to break it. @siriusfreak and @DenisSergeevitch rebuilt the pairs with own programs and got the same numbers.
- **Type:** planned test. The paces and spacings had been used before for likeness between whales. Nobody had looked at the change between alone and in company outside the development year.
- **After this PR a reader should believe:** a large male in the Gulf of Maine on average keeps the pace of its hunting clicks when another whale hunts at the same place, and is heard as loud. Whether it raises its voice is not known, because its distance is not.

It adds one row to the README table. The progress bar is unchanged.

## Evidence

- **Plan:** `experiments/who/company-plan.md`, commit e0bd5283c.
- **Why this comparison:** two whales meet the same food, so a likeness between them never shows that one matters to the other. Here a whale is compared with itself, known again by the spacing of its pulses, within three hours.

| In company less alone | Change, 95% | Limit | By the rule |
| --- | ---: | ---: | --- |
| Time between clicks | **+0.2% (-3.4 to +3.5)** | 8% | **no change beyond the limit** |
| Received level at the recorder | **-0.1 dB (-1.1 to +1.1)** | 2 dB | **no change beyond the limit** |

274 appearances in company, 407 pairs, 57 weeks, nine recorders. Whole weeks are drawn.

- **274 is no number of whales.** Appearances that may be one male counted once: 159 groups +2.0% (-1.6 to +5.8), 137 groups +1.9% (-1.9 to +6.2), 106 groups +3.1% (-1.0 to +7.9), all inside the limits, the last only just. The plan's minimum of 100 whales is not established (`company_groups.py`).

- **Would it have been seen?** A true change of 8% was found in 97% of tries, 2 dB in 90%.
- **Tried to break it:** companion surely another whale by its pulses, two companions or more, companion within 45 degrees, whale still at the same bearing, recordings within one hour, closer spacings, other weights, any week left out. In these the pace stays between -2.8% and +2.9%, the received level between -0.6 and +0.5 dB, and every interval holds 0.
- **Two checks that do not hold 0:** with a louder companion the received level is -1.8 dB (-3.4 to 0.0), with none louder +1.0 dB (+0.1 to +1.9). The split uses the level of the whale in company, so selection alone can give this pattern. Both rows are on the page with that explanation.
- **Weakest point:** a mean hides changes in both directions. The changes spread 1.11 times as wide (0.93 to 1.36) as between two times alone, so mixed changes of some 10% are not excluded.
- **Not in this test:** company within a few hundred metres, because the recorder gives no distance. Turns, dives and rare sounds.
- **"Alone" may not be alone** to the whale. A silent or a far one would not be seen. The limits hold as long as less than 56% (pace) and 45% (level) of the "alone" whales had company we missed. With appearances that may be one male counted once there is no such room for the pace.
- **What would refute it:** tags on two males that hunt together and apart on one day, with a pace more than 8% apart in one direction on most days.
- **Sources:** S-AEON in SOURCES.md, nothing new read.
- **Replay:** `experiments/README.md#alone-or-in-company`, three minutes from the published tables. No manual step.

## Before requesting review

- [x] I linked this PR and its owner in LOG.md and updated the open track.
- [x] I added a dated entry in DISCOVERY_REVIEWS.md with this PR link.
- [x] I checked the README discovery table and edited it only if a finding changed.
- [x] I updated the SOURCES.md use log and checked researcher credit, even for reused inputs.
- [x] I kept earlier results and linked any correction or failed theory.
- [x] I checked that no private, sensitive or unlicensed files are in the diff.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Vqa8tJKbwkNCjgzPtyBBMv
