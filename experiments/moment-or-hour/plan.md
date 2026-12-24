# Plan: are whales that hunt at the same moment more alike than whales of the same hour?

Written on 2026-12-24, before any score below was computed. Owner @abarsegov, with a Claude Code agent.

**Why.** Our tests of the Atlantic recorders found again and again that hunting sperm whales share the hour: whales heard an hour or two apart click at a similar pace. What a listener would add must show at the same moment, on top of the hour. In single tests that addition was too small to judge. [#2097](https://github.com/DenisSergeevitch/whales2human/pull/2097) found +0.05 to +0.07 in four measures, none certain. Over four measures together it was +0.21 (0.08 to 0.41) in two seasons and -0.04 (-0.19 to 0.09) in a third. So we ask it once with all recorders together.

**This is no confirmation on new recordings.** Every table here was used by us before, in #1978, #2022, #2097, #2233, #2310 and #2388. The likeness of whales heard at once is known for most of them, and for Blake Escarpment also that of whales an hour apart. The sum over all recorders and the difference asked here were never computed.

**Whales.** 16,337 tracks of hunting whales on 38 deployments of bottom recorders, 2017 to 2025 (`whales.csv.gz`, made by `build.py`). For each its times, direction, middle interval between clicks. Measure: the logarithm of the interval less the mean of the deployment.

**Pairs.** *At once:* two whales of one recording, heard together for a minute or more, in directions 60 degrees apart or more. *Of the hour:* two whales of different recordings of one recorder, middles 10 minutes to 2 hours apart, by the same rule for directions. The rule is there because a whale heard again later would be compared with itself. Numbers: 2,390 pairs at once on 262 days and 35,989 others ([output](supply.txt)).

**Score** ([`moment.py`](moment.py)). Likeness is the product of two whales' values over their mean square: 1 for the same pace, 0 for strangers. A straight line over the time apart, 10 minutes to 2 hours, is carried on to zero. **What the moment adds** is the likeness at once less that value. A pair weighs 1 / sqrt(pairs of the one x pairs of the other). 95% by drawing whole days of a recorder, 4,000 draws.

**What each result means**

| Interval | Reading |
| --- | --- |
| Holds 0 and ends below +0.10 | The moment adds less than its upper end. If a whale took up a share of another's deviation in pace, that share would be about what the moment adds, so it is below that end |
| Above 0 | Whales of one moment share more than the hour. That can be listening, one company, or conditions that change within minutes. No finding about listening without a further test |
| Below 0 | Our measure is at fault, or whales keep apart in pace |
| Anything else | Open |

**Only one of the two errors can fool us upwards.** If the shared conditions fade within half an hour, a straight line misses it and the moment seems to add +0.06 although it adds nothing (power, below). So a result near 0 is stronger than it looks, and one above 0 weaker. The opposite error: a whale that swims 60 degrees round the recorder within minutes and is paired with itself makes whales of the hour too alike. The readings for 90 and 120 degrees show whether that matters.

**Can the test see it?** ([output](power.txt)) Paces drawn anew for the same whales and times: if the hour fades in 2 hours, the error is 0.035 to 0.039. An addition of 0.05 is found in 36% of draws, 0.08 in 69%, 0.12 in 91%, and none in 4%.

**We expect** an interval that holds 0 and ends below +0.10.

**Without a vote:** 15, 30, 90 and 120 degrees, other limits of time, noise and loudness taken out, Virginia to Florida and Gulf of Maine alone, Blake Escarpment alone, without the three heaviest days.

**What it cannot say.** Whales less than 60 degrees apart as seen from the recorder are left out, so companions side by side are missing. Pace only. Nothing about codas.
