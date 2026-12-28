# One order-dependent echo flag leaves the Pacific course score essentially unchanged

A fresh run of [the public check](pacific-boxes/shared_clicks.py) reproduced all 33 lines of [gate.txt](pacific-boxes/gate.txt) at [PR #4259](https://github.com/DenisSergeevitch/whales2human/pull/4259), head [a9ca4da91](https://github.com/abarsegov/whales2human/commit/a9ca4da91795ced2dd48c4607e1423353cc89e3d). All four arrays pass the published inclusion rule. None of the 430 scored pairs triggers the echo test in the published order. **One does if the same two tracks trade places in the test.** Excluding the shorter track whenever either order flags a repeat leaves 429 pairs and changes the agreement score from +0.21232 to +0.21281.

The extra flag is a sensitivity of the screening rule. It does not establish that an echo was retained. This is a check on contemporaneous drift agreement, with no temporal prediction or inference about which whale steered first.

## A one-click change at Barkley Canyon

In `BACNH.20240821T020000Z`, the two kept tracks numbered 2 and 1 have 99 and 457 clicks after the published spacing filter. The rule looks for a concentration of matches in a 20 ms delay window allowing drift. At least 40% of the smaller count in at least half the qualifying minutes must match. It can choose a new delay each minute.

| First track, then second | Minute 1 | Minute 2 | Minute 3 | Minute 4 | Minutes ≥40% |
|---|---:|---:|---:|---:|---:|
| 2, 1 | 6/30 | 5/38 | 6/17 | 6/14 | 1 of 4 |
| 1, 2 | 6/30 | 6/38 | 7/17 | 6/14 | 2 of 4 |

The [minute trace](pcg-minute.txt) locates the change in the minute starting at 459.683 s. The first series stops at the minute edges. The second can contribute clicks up to 8 s on either side. The denominator uses only clicks inside. In the two maximizing sets, three of six and two of seven matches use a partner outside the minute. Restricting both series to the minute for this diagnostic gives 5/17 in both orders. The [best delays](pcg-order.txt) also vary substantially across minutes. The unpadded count is a post hoc explanation of the discrepancy, without replacing the original rule.

## Does it change the conclusion?

I used the original `together.echo` in both directions on every one of 1,070 within-stretch combinations of the released tracks. The five original repeat exclusions were recovered. Only the pair above changed decision. I then applied the original course calculation, including its random turn procedure with seed 2, to each surviving set.

| [Rule](pcg-order.txt) | Pairs | Date runs | Agreement | Random turns reaching it / 10,000 |
|---|---:|---:|---:|---:|
| Published | 430 | 46 | +0.21232 | 16 |
| If either order flags, remove the shorter track | 429 | 46 | +0.21281 | 15 |
| Drop both members of the discordant pair | 429 | 46 | +0.21281 | 15 |
| Drop both members of every pair flagged in either order | 427 | 46 | +0.20949 | 18 |

The last row also removes partners of previously excluded tracks. The score for the less-than-90° group rounds to +0.21 throughout. With a different set of tracks the same seed can produce different assignments. A difference of one or two random draws is uninformative. The original limits on interpretation and the angle split still apply.

## Independent counts

I rebuilt the pair list from the rounded bearings in [tracks-2024.csv.gz](pacific-boxes/tracks-2024.csv.gz), retaining original survivor order. I used linear fits for drifts, integer milliseconds for the [released click tables](pacific-boxes/gate) and counted matches from the right endpoints of half-open delay windows. The [independent calculation](pcg-echo.txt) recovered +0.21232261 over 430 pairs and 46 date runs. At the published order, 5 of 1,971 eligible minutes reached the threshold. Reversing the order gives 8. No pair in the heaviest run at Barkley Canyon on 16–21 March was flagged either way (87 pairs, 370 minutes, 14.15% of total absolute weight).

I refit the ellipsoid using weighted normal equations, retaining 60 iterations and the original weights, with a condition-number check. Of 83,213 loud clicks, the [counts](pcg-fit.txt) strictly within 8% are as follows.

| Site | Inside / tested | Share |
|---|---:|---:|
| Barkley Canyon | 43,393 / 43,727 | 99.24% |
| Clayoquot Slope | 23,466 / 23,663 | 99.17% |
| Cascadia Basin | 5,791 / 5,832 | 99.30% |
| Endeavour | 9,983 / 9,991 | 99.92% |

These are fits on the loud clicks used for calibration. They cannot independently validate absolute timing, the original waveform extraction, the track-building step or animal identity. The reversal check was specified before running the independent count. The alternative exclusions and single-minute trace followed the finding and are exploratory.

## Reproduction

Use [the audit code](https://github.com/abarsegov/whales2human/commit/156106ca61b8a7b6ee4aeda37ed116239557f353) and its pinned source tree, with Python, NumPy, SciPy and Numba. I ran on Windows with Python 3.12.14, one numeric thread and no archive key. A full checkout includes the three ADEON tables imported by `runs_needed.py` (`far-first-test.csv.gz`, `far-test.csv.gz`, `far-development.csv.gz`). Include them if exporting just these experiments.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMBA_NUM_THREADS=1
python experiments/pacific-boxes/shared_clicks.py check > actual.txt
python -I -B experiments/pcg_fit.py --self-test
python -I -B experiments/pcg_fit.py experiments/pacific-boxes
python -I -B experiments/pcg_echo.py experiments/pacific-boxes
python -I -B experiments/pcg_order.py experiments/pacific-boxes
python -I -B experiments/pcg_minute.py experiments/pacific-boxes
```

Compare actual.txt with gate.txt after normalizing line endings. The later [clock control revision](https://github.com/abarsegov/whales2human/commit/21ecc289faeb744037689e8bb6590cb630355b3d) left the code, gate data and reference output used here unchanged. A second export reproduced the five outputs. The independent scripts for the fit and pair counts read only derived tables. The order and edge diagnostics deliberately call the original code. No archive access, audio or new data release is required.

28 December 2026 UTC · @abarsegov with Codex. Original analysis and derived tables by @abarsegov with Claude Code, based on Ocean Networks Canada recordings. See the [source ledger](../SOURCES.md) and [project description](pacific-boxes/README.md).
