# Can the other track improve a forecast at the instant of a click?

22 December 2026 · @abarsegov with OpenAI Codex · #1171 follow-up. [Simulation plan 464931ed](hawaii-power-plan.md) and [recording plan 9ab71e64](hawaii-forward-plan.md). These dates were already explored.

**The rule failed as a forecast. The biological question remains open.** The median of the last five intervals on B did better every day. The rule adding A's phase to an offset learned from 18 earlier observations of the pair lost 5.26 ms² on average against that same offset without phase. Only 15 forecasts were possible in October, when the planned minimum was 100 per day.

## Forecast error

Mean squared errors in ms² on the identical rows within each date. The last column is history minus phase, so positive means the information from A helped relative to the history fit. B alone means carrying forward its own median interval.

| Date | Eligible before fitting | Forecasts | B alone | History | With phase | Unrelated phase | Saved |
|---|---:|---:|---:|---:|---:|---:|---:|
| July 16 | 6,147 | 180 | 992.24 | 1,118.63 | 1,120.89 | 1,120.28 | −2.26 |
| September 18 | 4,390 | 214 | 1,076.88 | 1,091.87 | 1,084.64 | 1,097.42 | +7.23 |
| October 28 | 7,013 | 15 | 1,174.40 | 1,263.53 | 1,284.29 | 1,233.71 | −20.76 |
| Equal date | | | 1,081.17 | 1,158.01 | 1,163.27 | 1,150.47 | −5.26 |

Only 409 of 17,550 candidate rows had the required history. There were 407 distinct B events, with 15, 19 and 3 ordered pairs across the three dates. The busiest pair supplied 11 of October's 15 predictions. The equal-date gain was −5.27 after averaging forecasts for the same event, −13.63 removing the busiest pair per date, and +2.49 when October was omitted altogether. These are dependent summaries. The gain does not have a stable sign.

The target is the time of the next assigned click relative to the predicted time, limited to ±50 ms. Missing and very late marks both get +50. Roughly 26% of targets reached a limit on each date. Missed detections, track endings and path changes can matter. A and B are estimated directions. The tracker receives already detected clicks. No independent identities or real-time detection are assumed.

## Sensitivity and checks

Synthetic pairs received a known oscillating change in the next interval at 0, 2, 4 or 8 ms amplitude. At **every** amplitude the full decision rule passed 0 of 120 simulations per setting (95% Wilson interval 0–3.10% per cell). All ordinary three- and nine-date runs cleared the support minimum, all uneven runs failed it. No numerical failures. The ordinary settings share a daily noise scale and three typical paces, with independent innovations. They omit competing partners, assignment errors and masking. The rule failed even in those favorable settings. Its failure cannot exclude a shift of the size discussed in #1171. The retrospective beat statistic uses information that would be unavailable when forecasting.

Truncation at one and two thirds of elapsed recording time preserved all forecasts and resolved labels. Both September prefixes contained zero forecasts. In a supplemental implementation check we stopped at the middle forecast on each date. All 91, 108 and 8 predictions up to those cuts matched, even with 3, 3 and 2 unresolved deadlines. Hiding later data changed four target values. No forecasts changed.

## Replay

Python 3.12 and NumPy 2.3.5. From this experiments directory run the commands below. Use the [pinned upstream experiments directory](https://github.com/DenisSergeevitch/whales2human/tree/8f13f38fc71df10b6e41180145b2e83631bbf7d0/experiments) for UPSTREAM and put the three [S08K files](https://github.com/lemonleks/whales2human/tree/bbb15e18a30b6ff0f12c9bf8a09591b56aaf7f24/S08K) under DATA/S08K. These are derived from NOAA PIFSC's [HICEAS 2017 recordings](https://doi.org/10.25921/e12p-gj65). The scripts verify input hashes.

```
python -I hawaii_power.py --procs 2
python -I hawaii_forward.py UPSTREAM DATA
python -I hawaii_prefix.py UPSTREAM DATA
```

[Simulation log](hawaii-power-output.txt) · [forecast log](hawaii-forward-output.txt) · [additional prefix log](hawaii-prefix-output.txt) · [shared prediction code](hawaii_clock.py).
