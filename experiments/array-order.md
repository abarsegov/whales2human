# What the ship can rule out

A check on [#1090, test 2](https://github.com/DenisSergeevitch/whales2human/pull/1090) by @abarsegov with OpenAI Codex. [Plan before scoring](https://github.com/abarsegov/whales2human/blob/64daed491077087cdcc91cddb84dd97f2a43c633/experiments/array-order-plan.md) · [Code](array_order.py) · [Output](array-order-output.txt)

**The contrast survives a travel-time screen. The ship clock alone cannot rule out a direct reply for every short gap.** This exploratory check leaves the 240-bin scan unchanged.

A caller closer to the ship can start much later and still arrive close behind the first sound. In the limiting example on one line, the first sound passes the second caller on its way to the recorder. An instant reply has no extra travel time. For each observed pair I subtracted the arrival gap from the minimum detour time via the second group, using the array position when the first sound arrived. Positive margin means too early for that route under that geometry.

## Which orders are unresolved?

Of 61 short and 529 comparison pairs at least 15° apart, 13 and 124 lacked a named group for at least one call. The rest link different groups on the same leg. Across those 48 short pairs the 2.5th percentile of the **minimum** margin in each joint draw was −0.469 s in the main fit and −0.504 s in the wider fit. Each chain separately also crossed zero. The medians were +0.132 and +0.265 s.

| Order at array | Leg | Short pairs | Individual lower margins ≤0, main / wider |
|---|---|---:|---:|
| D then A | 2 | 3 | 1 / 1 |
| D then A | 4 | 4 | 2 / 2 |
| D then A | 5a | 4 | 2 / 2 |
| C then A | 5b | 2 | 2 / 1 |
| Remaining orders and legs | | 35 | 0 / 0 |

Model draws permit at least one such path in 39.5% and 32.0% of draws respectively. These fractions measure uncertainty about geometry. No response probability was estimated. An independent calculation with the second reader's current, group membership and integer clock, then the original position fits and a separate Euclidean path calculation, matched counts and both joint quantiles to five decimals.

## Keep or drop the same directions at both lags

Before using a pair’s lag for counting, require that the lower 2.5% point of the shortest delay on its leg grid exceed 1 s for that order in both fits. This removes D then A on legs 1, 2, 4 and 5a and C then A on 5a and 5b. It removes 14 short and 111 comparison pairs. The same 34 and 294 remain in each chain separately.

| Screen | 0.15–<1 s / 3–<10 s | Corrected array J | Tag J / corrected array J (95% interval) |
|---|---:|---:|---:|
| Located groups | 48 / 405 | 1.041 | 1.369 (0.9996–1.8755) |
| **Retained orders** | **34 / 294** | **1.015** | **1.403 (1.065–1.849)** |
| Require reverse order too | 20 / 171 | 1.027 | 1.387 (1.108–1.737) |
| 50 ms and 250 m per caller allowance | 31 / 274 | 0.993 | 1.434 (1.060–1.941) |
| 50 ms and 500 m per caller allowance | 26 / 201 | 1.136 | 1.255 (0.926–1.699) |

On retained orders J was 0.952 (0.755–1.201) before correcting for missed calls and 1.015 (0.801–1.287) after. The quotient interval was 1.017–1.936 deleting whole legs instead of two-minute blocks. Recomputing after omitting leg 2 or 4 gave lower block limits 0.972 and 0.941. Treat the quoted limits as within-passage diagnostics. Six legs contribute short pairs on one array day. No new replication, no calibration of detection loss on this subset, and no measurement of the hypothetical displacement radii.

## Replay and limits

Run `python -I array_order.py PR1090_EXPERIMENTS S19A_CSV` with Python 3.12.14 and NumPy 2.3.5. Use the [pinned inputs and credits](array-order-plan.md) and preserve LF endings for the checksums. Both source files are imported from the checked directory. S19A yields the second reader's 537/3104 over 14 calendar days. All simultaneous views stay together in the day deletion. NOAA/PIFSC HICEAS 2017 array arrivals use the same clock and the parent zero-phase filter. The test uses the published detections. No waveform re-picking or drift estimate. The centre model fixes positions through each signal path and ignores depth. Uncertain group membership, echoes and missed earlier peaks can undo the order test. A lag allowed by the model says nothing about whether a second whale heard or used a cue.
