# Plan: do companies of small sperm whales off Hawaii differ in click pace?

Written on 2026-12-23, before a pace from any held-out recording was seen. Owner @abarsegov, with a Claude Code agent.

## Why

Whales heard at the same time click at a similar pace, in the [western Atlantic](https://github.com/abarsegov/whales2human/blob/claude/adeon-click-pace/discoveries/shared-pace.md) and [off California](https://github.com/abarsegov/whales2human/blob/claude/pacific-pace/discoveries/pacific-pace.md). Off California much of that may be the **kind** of company: many small whales click fast, one to three larger ones slowly. With the number of whales taken out, +0.20 (-0.13 to 0.49) was left of +0.53.

Off Hawaii most groups are females and young. If two companies of the same kind still differ in pace, the common pace belongs to that company, its food or its place. If not, the kind of company is enough.

## Data

NOAA's towed arrays of 2017 ([S08](../../SOURCES.md)), one-minute files. Encounters, hydrophones and the list of minutes come from the [coda data set](../hawaii-codas-card.md) by @yesetsissenov. [`windows.csv`](windows.csv) lists 1,441 windows of two minutes with their published checksums.

| Part | Windows | Encounters | Use |
| --- | ---: | ---: | --- |
| Development | 713 | 5 | those of [T-1090](../../theories/failed/distant-groups.md) and [T-1171](../../theories/current/side-by-side.md), all looked at |
| Held-out | 728 | 24 | **the test**. Being reduced to tables of clicks while this is written. Nobody has looked at those tables |

The held-out recordings were searched for codas before. We know of no comparison of pace between their whales.

## Measure

[`array.py`](array.py) and [`company.py`](company.py), in this commit. Whales, echoes, pace, pulse spacing, score, chance and interval are those of the [California test](../pacific-pace/plan.md). Three changes:

- The two hydrophones are 1 m apart and not 5 m, so delays are multiplied by five.
- A line of clicks counts as a whale only if at least 40% of its clicks have steady intervals. Less is often a mixture of whales in one direction.
- **Number of whales**: all lines of the window. A straight line in its logarithm is taken out of the pace, every day of an encounter weighing the same.

**Small** means a clear pulse spacing of 2.5 to 5 ms.

**Development** ([output](development.txt)): together with the number taken out +0.23 (-0.05 to 0.55), both small +0.39 (0.22 to 0.52), half an hour to two hours apart +0.35 (0.09 to 0.47). Four encounters, with typical paces of 0.49, 0.52, 0.56 and 0.64 s.

## Rules

A rule holds if its interval lies above 0 **and** at most 2.5% of the draws with whales of other encounters score as high.

1. **Companies differ beyond their number**: whales heard together, number of whales taken out. The main test.
2. **Companies of small whales differ**: whales heard together, both small.
3. **The pace stays with the company**: two whales of one encounter heard half an hour to two hours apart.

With fewer than 8 encounters there is no verdict on a rule. An interval that includes 0 means not confirmed.

**Reported without a vote:** the score as it is, noise and loudness taken out, pitch taken out, both faster than 1.2 s, two hours apart or more.

**A warning from development.** With noise and loudness taken out only +0.08 is left. With four encounters that says little, because any two numbers separate them. If the same happens in the test, we will say that the conditions of recording may make the companies look different.

## What it cannot say

- **Why.** The same food, depth or place would do it. A shared situation is no evidence that whales listen to each other.
- Whether a whale half an hour later is another whale. Rule 3 may compare a whale with itself.
- Pulse spacing at a towed array can be disturbed by the echo from the surface. It decides only who counts as small.

## Outcome (added 2026-12-23, after the score)

**No verdict.** The 728 held-out windows gave [88 whales, two of them with company](held-out.txt): one pair in 24 encounters. All minutes were read and checked. The clicks per minute agree with those published in the coda data set.

The five development encounters had been picked by others for their many whales, 100 to 560 clicks a minute. The held-out ones hold 5 to 200, mostly one whale or two. The published table of minutes would have shown this beforehand. We should have looked there before we froze the plan.

What is left is the development output. Four big companies clicked every 0.49, 0.52, 0.56 and 0.64 s, small whales together +0.39 (0.22 to 0.52). Four companies picked before the plan are a hint and no result.

After the score only a guard for too few pairs was added to `company.py`, because it stopped with an error.
