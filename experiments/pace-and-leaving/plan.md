# Plan: does a slow click pace foretell that whales leave?

Committed on 2026-12-23 before the pace was compared with later counts in the test seasons. Owner @abarsegov, with a Claude Code agent.

**Question.** Whales that hunt within hours of each other click at a similar pace ([#1978](https://github.com/DenisSergeevitch/whales2human/pull/1978), [#2022](https://github.com/DenisSergeevitch/whales2human/pull/2022)). Nobody has asked what that pace foretells. If it goes with how the hunt goes, whales may stay longer after one pace than after another.

**Seen so far.** 2018-2019 only, three recorders of ADEON, 526 station-hours: one spread slower, 6% fewer whales in the next three hours, -0.065 (-0.123 to -0.010) ([output](development.txt)). We tried windows of 1, 3, 3 to 6 and 6 hours there and chose three. The paces of the test seasons were used before for the likeness between whales, never with later counts. Counted for this plan: [station-hours](count.txt).

**Test.** [leaving.py](leaving.py) on 2017-2018 and 2019-2020 of ADEON and 2020-2025 of AEON, 3,680 station-hours of 24 deployments, once.

1. **Main:** number of whales heard per hour in the next three hours on the mean pace of this hour, with the number now and in the three hours before, noise, loudness, time of day and deployment held. Held if the 95% interval lies below 0.
2. **Is it a forecast?** The same with time turned round. A slow pace may just go with small or short visits, and then it says as much about the hours before. Held if forward less backward lies below 0.
3. **Failed** if the main interval reaches above 0 and its lower end is above -0.065.

**Power.** With paces shuffled and -0.03 planted the first test finds it in 87% of runs and the second in 50%, with -0.06 both in 100%. Nothing planted: 3% and 5% ([output](planted.txt)).

**Prediction.** The first held, the second open.

**Limits known now.** The count is of whales heard in three recordings an hour. Fewer may mean gone, silent, or out of range. The same whale is in both hours, so this is about a company and not about a reaction to another whale. Mean and spread of the pace come from the whole deployment.

## Outcome, scored once at 14:19 UTC

**Failed.** Next three hours -0.020 (-0.042 to +0.001), three hours before -0.031 (-0.056 to -0.006), forward less backward +0.011 (-0.018 to +0.039) ([output](test.txt)). Slow clicks go with slightly fewer whales, before as much as after. They do not foretell that whales leave. An effect as large as in 2018-2019 is excluded. Dropped.
