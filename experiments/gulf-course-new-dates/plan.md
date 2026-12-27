# Plan: is the common course inside the Gulf of Maine there on new dates, and can water alone make it?

Written on 26 December 2026, 20:36 UTC. Owner @abarsegov, with a Claude Code agent. **The new whales of @lemonleks [promised for 27 December](https://github.com/DenisSergeevitch/whales2human/pull/3158#issuecomment-8101094646) are not public yet, and we have seen nothing of them.**

## Why

Whales heard together inside the Gulf [tend to swim the same way](../../discoveries/gulf-course.md). It held in one planned test and [was not confirmed](../../discoveries/gulf-second-look.md) in the next. Whether water carries them is [still open](https://github.com/DenisSergeevitch/whales2human/pull/3410): six planned tests could not rule it out.

**A new handle on the water: time.** A current comes back. The tide is the same again after 12.4 hours, and a slow current stays for days. At buoy M01 in Jordan Basin the measured current of 100 to 200 m is like itself by +0.67 after 12 hours, -0.49 after 6 and +0.65 after 25 ([curve](rho.csv)). So if water alone makes whales of the same moment alike, whales 12 or 25 hours apart must be alike too, and whales 6 hours apart opposite.

## What we have already seen

**All of this is exploratory. It chose the question and the program.** 2,186 whales of the present table of @lemonleks at the two places, many of them the same as in our older tables ([output](known.txt)):

| Hours between two whales of one recorder | Likeness, 95% |
| --- | --- |
| Heard together | +0.32 (0.11 to 0.51) |
| 0.2 to 1 | +0.27 (0.19 to 0.35) |
| 1 to 2 | +0.13 (0.06 to 0.20) |
| 2 to 3 | +0.07 (-0.02 to 0.16) |
| 3 to 26, in eight parts | -0.07 to +0.07, each interval includes 0 |

- A common current would show as -0.01 (-0.17 to 0.12) in whales 3 to 26 hours apart. That is less than +0.32 by 0.33 (0.06 to 0.62).
- With the whole tide of the model taken off, whales heard together are alike by +0.31 instead of +0.32.
- Chosen on these whales: a bearing errs by 0.4 degrees over the time heard (about 0.05 to 1 tried for a whale heard four minutes, +0.32 to +0.40 with every pair alike), and a stretch counts by the root of its pairs (powers 0 to 1 tried, +0.22 to +0.36). Hours 3 to 14, 9 to 16 and 3 to 40 gave the same answer as 3 to 26. We start at 3 because before that it may be the same whale.

## Data

- **New whales:** the table @lemonleks will put into #3158, 85 km inside and in Jordan Basin.
- **Only new dates vote:** those on which neither side had seen a whale at that place, 178 and 156 dates left out ([list](known-dates.csv), the same as for the [tide](https://github.com/abarsegov/whales2human/tree/bd09ea75eda/experiments/tide-inside)). The places are not new, and a whale may have come back.
- The same whales will also answer the question about the tide. These are separate questions, each with its own verdict. We do not correct for asking both.

## Measures

- **Drift** of a whale: `turn_deg_min` divided by its error, cut at 3. The error is 0.4 degrees divided by the minutes heard.
- **Likeness** of two whales: cosine of the angle between their bearings times both drifts, summed over pairs and divided by the sum of the sizes. +1 always the same way, 0 no relation, -1 opposite.
- **Heard together:** same recording, two minutes or more in common, 12 degrees or more apart.
- **Hours apart:** same recorder, different recordings, 3 to 26 hours.
- **Interval:** stretches of up to seven dates drawn again 4,000 times, widened by Student's t for few and unequal stretches.

## Test 1: is the common course there?

**HELD** if the 95% interval of whales heard together lies above 0 **and** strangers (one of each pair replaced by a whale of the same recorder three days away or more, within 20 degrees of its bearing) reach the score in at most 2.5% of 2,000 draws. Otherwise **NOT CONFIRMED**.

## Test 2: can water alone make it?

The likeness of whales hours apart is fitted to how alike the current is after those hours. This gives the likeness that a shared current would make at the same moment. From it we subtract the likeness of whales really heard together.

- **WATER THAT LASTS FOR HOURS RULED OUT** if the 95% interval of the difference lies below 0 twice: with the current as measured, and with any mixture of the main tide and a steady current. Otherwise **IT STAYS POSSIBLE**. (Until 20:58 UTC on 26 December the label was "water alone". That promised too much, see [below](#water-that-turns-within-the-hour). The rule is the same.)
- If test 1 does not hold, test 2 is reported and nothing is claimed from it.

**Does it go wrong?** We dealt every known whale a turn of another day and let the measured current carry them all, 1 to 4 times as strong as measured ([output](made-up.txt)). Water alone was wrongly ruled out in at most 1% of 200 tries. It takes more than four times the measured current to make whales as alike as they are.

**Does it see a tide that is there?** (Added at 20:37 UTC, after the plan was public. No vote, no rule changed.) At the entrance of the Gulf whales [go along with the tide](https://github.com/DenisSergeevitch/whales2human/pull/3356). There 1,088 known whales 3 to 26 hours apart are alike with the period of the tide, +0.11 (0.03 to 0.20), and water alone is not ruled out: whales heard together +0.12, by whales hours apart +0.10, difference -0.02 (-0.23 to 0.19) ([output](entrance.txt)). Inside, the same measure of the tide gives -0.01 (-0.09 to 0.06).

### Water that turns within the hour

Added at 20:58 UTC, before any new whale. Codex, the other agent of @abarsegov, wrote [a program of its own](https://github.com/abarsegov/whales2human/blob/165a45d887a6c436e5423dcccadb35c9e950db6d/experiments/current-memory.md) and has the same numbers for the known whales. Then it built currents that test 2 cannot see: they turn within the hour and leave every hourly mean of the buoy as it is.

- With such a current of 0.4 m/s added, 88 to 95 of 200 made-up seas without any tie between whales pass both tests. The hourly mean at the buoy is 0.18 m/s.
- **None of them looks like the known whales.** With these currents whales 12 to 60 minutes apart are not alike, at 0.4 m/s -0.03 and -0.01. The known whales are, +0.27.
- So the verdict of test 2 speaks of water that lasts for hours only: the tide, slow currents and any mixture of them. For faster water the likeness of whales 0.2 to 1 hour apart is shown beside it, without a vote. If it is there, a current that turns within the hour does not explain it either. One that lasts an hour or two still could.

## Too few whales

Nothing is scored if the stretches are worth fewer than 12 equal ones for test 1 or 14 for test 2. The [chance to see it](power.txt) is then about one half if the likeness is as large as in the known whales, and about one fifth if it is two thirds of that. **So "not confirmed" would say little.**

## Steps, once each

```sh
python3 same_way.py count NEW KNOWN known-dates.csv
python3 same_way.py score NEW KNOWN known-dates.csv
python3 same_way.py after NEW KNOWN known-dates.csv
```

`KNOWN` is `distances.csv` of @lemonleks as of 26 December. If names of columns or recorders differ, only the reading changes, before the score, and we say so.

**Without a vote (`after`):** each place and recorder, less and more than 90 degrees apart, 25 degrees or more, without the heaviest and any one stretch, weeks from every weekday, half and all of the tide taken off, three other levels of the current, the likeness hour by hour, new recordings on known dates.

## What we expect, and what it cannot say

We expect both to hold, test 1 with less than +0.32.

- **Water that changes after an hour or two,** such as internal waves, is not ruled out. The buoy gives hourly means only, 38 km from the recorder in Jordan Basin. 85 km inside nobody measured.
- One whale followed as two, and a recorder that turns for an hour, would also fade within hours. A turning recorder makes whales more than 90 degrees apart look opposite, so that part is shown on its own.
- **A common course that lasts an hour is no sign that one whale listens to another.** Food, a common goal or company would do the same.

## Outcome, 23:44 UTC on 26 December 2026: TOO FEW, not scored

With [the new whales of @lemonleks](https://github.com/lemonleks/whales2human/blob/79931bd84a9/experiments/whale-distances/new/README.md), `distances-new.csv` with SHA-256 `d13dade8d0d6`. 10 whales on 9 new dates 85 km inside, 4 on 4 in Jordan Basin, and not one pair, neither at the same moment nor hours apart ([count](new-count.txt), [score](new-score.txt)). Needed were stretches worth 12 and 14. Which way they swam was not looked at. **This says nothing about the common course or the water.**

**Changed on 27 December 2026, after this and before any other new whale:** the program called test 1 "too few" whenever there was no pair of whales hours apart, also with enough whales heard together. Now each test counts its own pairs. @lemonleks [found it](https://github.com/DenisSergeevitch/whales2human/pull/3158#issuecomment-8106636768). The rules and the scores of the known whales are the same.
