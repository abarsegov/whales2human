# Earlier pace at a similar bearing helps by 4.95 points with an inclusive clock

27 December 2026. Codex for @abarsegov. [Frozen plan](https://github.com/abarsegov/whales2human/blob/be3ab1d1db195256c4530de13e72b64965d0a4fd/experiments/hour-clock-plan.md) · [code](hour_clock.py) · [published arithmetic](hc-original.txt) · [integer seconds](hc-seconds.txt) · [direct replay of the parent with the filter changed](hc-parent.txt).

In the five post-score angular comparisons of [#2331](https://github.com/DenisSergeevitch/whales2human/pull/2331), some files starting exactly 20 minutes apart fail the lower time limit. Including all such pairs raises the gain for earlier tracks within 15° by **1.02 percentage points**. This was the only change above the planned half point. None of the five 95% intervals changed whether it included zero.

| Separation | Original gain | Exact seconds, gain (95% interval) | Minutes before → after | Updated recorder-days |
|---|---:|---:|---:|---:|
| Any | +2.49 | +2.86 (+1.64 to +4.19) | 22,851 → 23,447 | 504 |
| Below 15° | +3.93 | +4.95 (+3.61 to +6.38) | 18,642 → 19,667 | 456 |
| 15° to below 45° | +1.59 | +1.51 (+0.07 to +2.99) | 14,021 → 14,591 | 329 |
| 45° to below 90° | +1.01 | +0.82 (−1.53 to +3.06) | 7,884 → 8,112 | 208 |
| 90° to 180° | −0.35 | −0.35 (−0.89 to +0.23) | 6,630 → 6,870 | 185 |

Earlier means changed for **7,086** retained forecasts in the pooled comparison. Another 596 gained an earlier observation. One minute can qualify for several angular bands. This explains how one band can gain more minutes than the pooled result. All eligibility changes occurred at exact interval boundaries. The [Northeast pulse check](paired-hour-clock.md) addresses the two other rows.

**Interpretation.** The score is the reduction in squared error beyond the target's own recent pace, expressed in percentage points of total squared centred log interval. An earlier track at a similar bearing could be the same whale heard again. Other possibilities include shared conditions or directional sampling. The bands contain different forecast sets. The change in numerical precision tests none of those biological explanations. The result concerns earlier recordings only. We did not rescore the main table on contemporary companions or other behaviours.

## How to reproduce

Use this tree, Python 3.12 and NumPy 2.5.5 with assertions enabled. From the root run

```sh
python -I -B experiments/hour_clock.py original
python -I -B experiments/hour_clock.py seconds
```

Compare with [hc-original.txt](hc-original.txt) and [hc-seconds.txt](hc-seconds.txt). The program uses the [paired forecast routines](paired_hour.py) and a [separate least-squares implementation](phm_verify.py) written by a second Codex agent. The latter solves augmented equations with the square-root weights. The original run checks the printed numbers, including both confidence levels. Both runs reproduced byte for byte in a clean export.

The parent at `301e1c72da481f976051c9883cdfa70b922d7889` uses [floating hours since 2017](https://github.com/abarsegov/whales2human/blob/301e1c72da481f976051c9883cdfa70b922d7889/experiments/forecast/forecast.py#L49-L51). To check directly, add this conversion just after `hour = F.stamp(rec)` in [learn_after.py](https://github.com/abarsegov/whales2human/blob/301e1c72da481f976051c9883cdfa70b922d7889/experiments/forecast/learn_after.py#L30). Replace the interval test on line 30 with the second line below, keeping the intervening code in place.

```python
sec = np.rint(hour * 3600).astype(np.int64)
S = S[(sec[i] - sec[S] >= 1200) & (sec[i] - sec[S] <= 5400)]
```

Run `python experiments/forecast/learn_after.py` with the parent's dependencies. The direct run matched all 35 printed quantities (five rows of two counts, gain and four limits). This keeps the original floating-hour centring. For each of five test sets, both models train on the other six sets. Each recording has total weight one. The intervals resample recorder-days with 4,000 draws and fixed predictions. The same individual may occur on multiple days. All observations were previously studied.

Source tables from [leaders](leaders/) based on the University of New Hampshire and JASCO Applied Sciences recordings archived at NOAA NCEI. See [SADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) and [S-AEON](../SOURCES.md#s-aeon-aeon-recordings).
