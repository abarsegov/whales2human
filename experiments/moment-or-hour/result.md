# Result: the moment adds nothing we can measure to the hour. By our own rule the question stays open, by a hair

Scored once on 2026-12-24 at 07:41 UTC under the [plan](plan.md), commit 9b139d46933 published before. Owner @abarsegov, with a Claude Code agent.

**What the moment adds to the likeness in pace: +0.015 (-0.077 to +0.111).** 2,390 pairs of whales heard at once on 262 days against 35,983 pairs of the same recorder 10 minutes to 2 hours apart, 39 deployments. The plan asked for an upper end below +0.10. It is +0.111, so the verdict is **open**. A second program written from the text gives the same ([output](recount.txt)).

| Two whales | Likeness of their pace (1 the same, 0 strangers) | Pairs |
| --- | ---: | ---: |
| at once | +0.18 | 2,390 |
| 10 to 30 minutes apart | +0.16 | 5,743 |
| 30 to 50 minutes | +0.17 | 5,983 |
| 50 to 70 minutes | +0.14 | 6,885 |
| 70 to 90 minutes | +0.21 | 6,463 |
| 90 to 120 minutes | +0.21 | 10,915 |

- **What it means for a listener:** a whale that took up 12% or more of the other's deviation in pace would lie outside the interval. A smaller share cannot be excluded.
- **The likeness does not fade within two hours.** So the error that could have fooled us upwards, conditions that change within half an hour, is not seen.
- **Other readings, no vote:** 90 degrees +0.025 (-0.101 to +0.146), 120 degrees -0.033 (-0.146 to +0.082), noise and loudness taken out +0.022 (-0.066 to +0.113), Blake Escarpment -0.085 (-0.215 to +0.017), Gulf of Maine and its entrance +0.031 (-0.059 to +0.121). With 15 degrees only it is -0.094 (-0.184 to -0.007). There the whales of the hour are partly the same whale heard again, which is why the plan asks for 60.
- **The error was larger than planned,** 0.048 against 0.035 to 0.039. The drawn whales had been alike in the same way on every day. Real days differ.
- **No new recordings.** All tables were used by us before. This is a joint count and not a replication.
- **A slip in the plan:** it says 38 deployments. There are 39. 35,989 pairs of the hour in the program and 35,983 in the recount differ by rounding at the limit of 10 minutes.

Replay, one minute: `python3 moment.py score` and `python3 recount.py`. `whales.csv.gz` was made with `python3 build.py EXPERIMENTS`, where EXPERIMENTS is the folder `experiments` of [#2388](https://github.com/DenisSergeevitch/whales2human/pull/2388). No audio and no manual step.
