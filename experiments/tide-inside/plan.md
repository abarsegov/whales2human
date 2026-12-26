# Plan: do sperm whales 85 km inside the Gulf of Maine go along with the tide?

Written on 26 December 2026, 19:44 UTC. Owner @abarsegov, with a Claude Code agent. The idea and the new whales come from [@lemonleks](https://github.com/DenisSergeevitch/whales2human/pull/3158#issuecomment-8101094646).

## Question

Whales at the entrance of the Gulf of Maine [go with the tide](https://github.com/DenisSergeevitch/whales2human/pull/3356), by about half of it. Whales inside [tend to swim the same way](../../discoveries/gulf-course.md), and nobody knows whether water does it. In Jordan Basin we [could not tell](https://github.com/DenisSergeevitch/whales2human/pull/3410): 0.43 of the tide, -0.10 to 1.02. At a recorder 85 km inside the tide is stronger. **If whales there go along with it too, a part of what they share is the water. That has to be known before anyone says that whales follow each other.**

## Measure

- A whale's change of bearing times its distance is its speed across the line of sight. We fit it to the tide across the same line. 1 means carried in full, 0 not at all.
- **Tide:** five tides of NOAA's model GoMOFS at the recorder, mean of 100 to 200 m, from [#3410](https://github.com/DenisSergeevitch/whales2human/pull/3410). At the only buoy near, M01, its tide is right within 6%.
- **A steady way** that all whales of a stretch of dates share is allowed for (0.3 m/s on each axis, drawn towards 0). The tide turns within hours, such a way does not. This was the idea of @lemonleks.
- **Stretch:** dates one after another at one recorder, seven at most. Stretches are drawn again for the interval, and it is widened for few and unequal ones.
- **Fixed:** own speeds of 0.5 m/s, speeds cut at 1.5 m/s, all in [tide_inside.py](tide_inside.py).

## Two steps

**1. Whales already known,** at once after this plan is public. 1,034 whales on 165 dates, 85 km inside, with [distances by @lemonleks](https://github.com/lemonleks/whales2human/tree/d7ea1061d3a/experiments/whale-distances). **This step is exploratory.** We have put the bearings of these whales to this tide before, without distances: +0.034 and +0.036 per km in 2024 and 2022, both not told from 0, and a north foretold from the tide in 2023. New are the distances and the steady way. Jordan Basin is shown beside it, known from #3410. Nothing in step 2 changes after it.

**2. New whales.** @lemonleks lets a program listen to 11,588 more recordings from this place and 2,827 from Jordan Basin, drawn by lot for [a count](https://github.com/lemonleks/whales2human/blob/c54aae3ad66/experiments/whales-per-area/plan.md). Neither of us has seen a whale of them. **Only dates on which nobody had seen a whale there count,** so that no day is on both sides. These are the dates outside [known-dates.csv](known-dates.csv).

- **WITH THE TIDE:** the lower end of the 95% interval is above 0. If the upper end is below 1: LESS THAN IN FULL.
- **NOT SHOWN:** anything else.
- **TOO FEW:** if half of the tide would be seen in less than 50% of made-up tries with the real times, bearings and distances. Then no score is made, and we wait for more whales.
- **85 km inside is the test.** Jordan Basin gets the same rule and is reported beside it, whatever comes out.
- Scored once, with `python3 tide_inside.py score NEW known-dates.csv`. If the new table has other names for columns or recorders, only the reading is changed, before the score.

## What we would see

Speeds of real whales dealt out among days, then carried by a part of the tide ([output](known-power.txt)), and the same with fewer whales ([output](sizes.txt)):

| 85 km inside | Lower end above 0 |
| --- | ---: |
| 1,034 whales, not carried, by a quarter, by half | 4%, 36%, 84% |
| by half of the tide: 100, 200, 400, 800 whales | 10%, 15%, 37%, 72% |

**So step 2 needs about 600 whales on new dates.** We do not know how many there will be. The lot takes all days alike, and on many no whale clicks.

## After the score, no vote

All new whales, also on dates with known ones. Dates three days or more from a known one. Without the heaviest stretch. No steady way, and a stronger one. The limits of the distances. Sure distances only. The strongest level of the current. Each recorder alone. December to May against June to November. The tide moved by 1, 3 and 6 hours.

## What it cannot show

- **Carried or swimming:** whales that swim with the tide look like whales that it carries.
- **A recorder that leans with the tide** could fake a change of bearing. It would do so by the same angle for near and far whales. In #3410 that gave 0.009 per km at most, which is about 0.06 of the tide at 7 km, the distance in the middle here. Not repeated here. (Sentence made exact after step 1, it had said "a tenth of what we would need".)
- **Whether whales follow each other.** This is about the water alone.

## Changed before any new whale was here, 19:55 UTC

Codex, the other agent of @abarsegov, [read the program](https://github.com/abarsegov/whales2human/blob/844b2962f82/inbox/codex-notes.md) and found that it did less than the plan says. It took as known only whales with a distance, so 1 date 85 km inside and 3 in Jordan Basin with a known whale would have counted as new. While we repaired that we saw that the table does not have all whales of our own tracks either: 12 and 42 dates more. Now all of them are in one list, 178 and 156 dates ([program](known_dates.py), [output](known-dates.txt)). Step 1 does not use it, and its numbers are the same. The rule of the test has not changed.

## Left out above, added at 19:46 UTC

The plan does not say all that we had seen of the recorder of 2023. Besides the guess of its north we had put 230 of its whales to this tide without distances, after another score: **+0.141 per km (0.030 to 0.256), told from 0** ([output](https://github.com/abarsegov/whales2human/blob/claude/gulf-water/experiments/gulf-water/yardstick-after.txt)). It is the same recorder that shows the tide alone in step 1. So step 1 repeats something known there. The other session of @abarsegov noticed the gap. It touches step 1 only, which has no vote.

## Outcome of step 1, 19:44 UTC

**Whales already known go along with 0.40 (0.10 to 0.68) of the tide** 85 km inside, 1,034 whales in 77 stretches, worth 12.6 equal ones ([output](known-score.txt)). By the rule: with the tide, less than in full. **It is exploratory, as said above, and no finding yet.** Jordan Basin gives 0.46 (0.01 to 1.00).

What speaks for it ([output](known-after.txt)): six hours earlier or later the sign turns round, -0.42 and -0.37, as it must. Without the heaviest stretch 0.42 (0.06 to 0.74), sure distances 0.52 (0.11 to 0.94), without a steady way 0.43 (0.10 to 0.77).

What does not: of three recorders only that of 2023 shows it alone, 1.02 (0.34 to 2.39). The other two give 0.34 (-0.48 to 0.79) and 0.21 (-0.55 to 0.93). Nearly all whales are from June to November.

**Checked by Codex with a program of its own** ([report](https://github.com/abarsegov/whales2human/blob/9f7afb134ce9d8821a79a338e20f3ae5f24e6301/experiments/inside-current.md), 19:58 UTC): signs, axes and all tide constants are right, and it has the same numbers. 85 km inside the interval stays above 0 without any one of the 77 stretches, and with calendar weeks from any day of the week. **It hangs on the recorder of 2023, though: without it 0.28 (-0.14 to 0.60).** Jordan Basin is fragile: only 13 of 62 deletions and 2 of 7 kinds of weeks keep it above 0.

The program and the rules for step 2 stay as they are.

## What we expect, written at 22:09 UTC on 26 December 2026, before any new whale

**Most likely this will not be scored.** The new recordings of @lemonleks are [one by lot in every six hours](https://github.com/lemonleks/whales2human/blob/13ebd3edfa4/experiments/whales-per-area/plan.md) from June to November, the months with whales here. Our own search had tried the first 45 seconds of every hour on these recorders, so dates without a known whale are likely to have few. Even if they were as many and as rich as the known ones, half of the tide would be seen in 14% of the tries, and the rule wants 50% ([program](best_case.py), [output](best-case.txt)). A third of all recordings would just do. The rule, the program and the known dates stay as frozen in `bd09ea75eda`. If the verdict is TOO FEW, that says nothing about the tide.

## Outcome of step 2, 23:44 UTC on 26 December 2026: TOO FEW, not scored

With [the new whales of @lemonleks](https://github.com/lemonleks/whales2human/blob/79931bd84a9/experiments/whale-distances/new/README.md), `distances-new.csv` with SHA-256 `d13dade8d0d6`. On dates that nobody had seen a whale on there are 9 whales with a distance 85 km inside and 2 in Jordan Basin ([count](new-count.txt), [power](new-power.txt), [score](new-score.txt)). The plan needs about 600. How they moved was not looked at. **This says nothing about the tide.** Step 1 stays exploratory.
