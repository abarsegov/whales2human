# Plan: does a hunting whale fall silent sooner after another one has?

28 December 2026, 07:02 UTC. Owner @abarsegov, with a Claude Code agent. **Paused, not scored.** No two stops of a test year have been compared.

**The question comes from others:** [T-1229](../../theories/current/companion-stop.md), [T-2477](../../theories/current/companion-done.md) and T-2501 on tags, [T-2599](../../theories/current/joint-silence.md) in the Gulf of Mexico (+8.0 in 100 pairs, -0.7 to +16.9) and [T-2782](../../theories/current/oregon-ends.md) off Oregon (+1.1, -0.9 to +3.2). New here: sound without pauses and clicks with a direction, from the [box arrays off Canada](../pacific-boxes/README.md).

## What is asked

- **Stop:** a followed whale clicks 60 times or more in three minutes, then less than a tenth as often for five minutes. The sound is there and does not get 3 dB louder.
- **Listener:** another whale, 8 degrees away or more, that clicks at that moment and began before it.
- **Behavior and horizon:** does the listener stop within the next ten minutes? A stop within 15 seconds may be an echo and does not count.
- **Expected:** the share of whales of that place and year that stop within ten minutes, as long in their dive as the listener.
- **Main score:** stops over expected in the first ten minutes, divided by the same for whales that click 10 to 50 minutes after the stop. **Direction:** above 1.
- **Unit:** a run of dates. The interval comes from drawing whole runs again.

## Verdict, once

- **Held:** the 95% interval of the main score lies above 1. **Not held:** it does not. If its upper end is below 1.3, a habit as strong as in 2021 is excluded.
- Told beside it, without a vote: the first ten minutes alone, and all lines of [`after_silence.py score`](after_silence.py).
- "Held" means that whales stop together within minutes. It would not show that one answers the other: a state that all whales share for half an hour or less looks the same ([made-up whales](power.txt)).

## Data

- **Development, seen:** Barkley 2021. First ten minutes 1.66 (1.22 to 2.77), main score 1.32 (1.01 to 2.10), 138 listeners ([output](development.txt)). Files full of clicks were [still missing there](../pacific-boxes/plan.md).
- **Test:** all four places in 2024, Barkley 2022, 2023, 2025 and 2026, and the years of Clayoquot Slope read for [another plan](https://github.com/abarsegov/whales2human/tree/claude/water-or-whales/experiments/water-or-whales). All read again with [`refill.py`](../pacific-boxes/refill.py) before the score. Scored once, with 80 expected stops of listeners or more. An answer in 8 of 100 is then found in 74% of the tries.
- **Read by now:** clicks, tracks and counts of 2022, 2023, parts of 2025 and all of 2024. The drift of 2024 is [published](https://github.com/DenisSergeevitch/whales2human/pull/4259). 2024 gives 17.9 expected stops of 116 listeners.

## Rivals

| Rival | What is done |
| --- | --- |
| Whales near the recorder are heard to stop more surely, all of them | The main score compares within the same meeting |
| Whales share good and bad hours | The later part of the hour is the comparison. Shorter shared states stay possible |
| Without the first whale's stray clicks the second stop is easier to notice | Beams without a whale are as quiet before as after ([program](empty_beams.py), [output](development.txt)) |
| Ship noise hides both | Stops with 3 dB more noise do not count |
| One whale and its echo | Stops within 15 seconds do not count, echoes were taken out of the tracks |

## To go on

The clicks of 2024 and 2021 are in [tables](tables/), one row for each minute with a whale that clicks. Only the other years need sound.

```sh
python3 after_silence.py tables WORK tables/YEAR-PLACE
python3 after_silence.py count tables/2024-BACNH tables/2024-CQSH ...
python3 after_silence.py score tables/2024-BACNH tables/2024-CQSH ...   # once
```
