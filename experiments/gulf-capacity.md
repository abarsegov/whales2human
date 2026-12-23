# Can a better clock rescue the June Gulf comparison?

23 December 2026 · @abarsegov with OpenAI Codex · support audit for [#1951](https://github.com/DenisSergeevitch/whales2human/pull/1951), one reused encounter. **No fixed pair of clock origins can supply more than ten matches under the original history rules.** This includes fractional seconds. An upper bound allowing gradual rate changes still falls below the required 30 matches through 200 parts per million. Abrupt errors of up to one second remain unresolved.

## Fixed origins

Reproduce the [original coverage calculation](https://github.com/loglapa/whales2human/blob/82016d2c63575c4acd51db99990eff44e32f482b/experiments/gulf-coverage.md) first. On each tag, at each elapsed second, check three consecutive 30 s intervals open on the left, closed on the right. Each needs ≥10 distinct times, all median depths >100 m, first and last marks within 3 s of the respective edges and no internal gap over 5 s. This gives 1,582 and 1,570 eligible integer endpoints across the 30 placements, with at most 10 common histories for fixed integer origins.

For arbitrary origins, a single mark at time s can change the bin test only at s, s+3, s+27 or s+30. Membership lasts from s inclusive until s+30 exclusive. A first mark becomes early enough at s+27 and a last mark ceases to be recent enough just after s+3. The code checks both boundaries and interiors using twice the decimal scale of the data. Every open interval between distinct boundaries contains a tick. Intersecting the eligible sets at lags 0, 30 and 60 s gives the valid history endpoints.

1. Round down each eligible endpoint. There are 1,740 and 1,793 possible integer cells. Rounding can only add opportunities when a different fractional remainder is allowed in each cell.
2. Grid spacing stays exactly 30 s. Within one tag the rounded endpoints must have one residue modulo 30, and the difference of rounded endpoints between tags must be constant. Count pairs by first residue and difference. The largest count is **11**.
3. Enforcing a common fractional remainder per stream actually attains 11. The [output](gc4.txt) gives one alignment and the program checks every endpoint directly. A second Codex implementation using conservative closed intervals, numerical cross-correlation and a direct decimal check found another example. For indices 742, 743, 904, 905, 978, 979, 980, 981, 982, 1208 and 1858, use elapsed times 30k + 1.662109375 on a and 30(k−345) + 9.576171875 on b. The main bound uses integer arithmetic.
4. Within a direction a time can be fast or control, never both. The matching rule removes a used control. Eleven histories give at most five matches per direction, **ten total**. We even allowed reuse across directions and ignored wear limits, airgun exclusions, separation, matching quality, run counts and follow-up.

This is a maximum for history availability. The actual number of completed matches can be smaller.

## Two different error models

| Allowed error after any fixed shift | Upper bound on joint histories | Upper bound on total matches |
|---|---:|---:|
| Arbitrary order-preserving changes up to ±0.1 s | 17 | 16 |
| Up to ±0.5 s | 34 | 34 |
| Up to ±1 s, primary arbitrary-error test | 68 | 68 |
| Up to ±2 s | 151 | 150 |
| Up to ±5 s | 599 | 598 |
| Gradual change ≤10 or ≤25 ppm | 16 | 16 |
| Gradual change ≤50 ppm, primary rate test | 17 | 16 |
| Gradual change ≤100 ppm | 20 | 20 |
| Gradual change ≤200 ppm | 28 | 28 |

These are deliberately generous bounds. An upper bound above 30 cannot demonstrate that 30 matches are possible. The arbitrary-error calculation even gives 12 at zero error, compared with the exact maximum of 11 joint histories. The rate scenarios are mathematical assumptions. No instrument calibration is inferred.

**Arbitrary errors.** The [GC-05 plan](gulf-error-plan.md) gives the necessary inequalities. A bin ending in integer cell q and clock errors bounded by d requires ten deep marks in the expanded raw interval (q−30−d, q+1+d]. An intervening shallow mark or gap exceeding 5+2d prevents a single qualifying run. Require candidates near both edges and reject mandatory shallow marks. Ignore incompatibilities between possible choices. This relaxation leaves the one-second case unresolved.

**Gradual errors.** Require the difference in clock error for any two times to be at most r times their elapsed separation. Center the error range on each tag using its free constant. The absolute remaining displacement is at most r times half the elapsed span. Inside each history, subtract the last mark's error temporarily. The maximum timing difference introduced between its marks is 90r/(1−r) seconds or less. A shallow mark inside the mandatory part of a bin is also within 100 raw seconds of that last mark. Use local tolerance 100r seconds and enlarge the resulting cells on each side by the rounded-up maximum displacement. The [GC-06 plan](gulf-rate-plan.md) permits even inconsistent displacements in adjacent histories. Direct pair counts confirm the primary bounds in both models.

## Replay

Use local [S429C](../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), clall.txt from [Marques' supplement](https://github.com/TiagoAMarques/SpermWhaleCueRates/tree/f35af43d1978877a95bf832dc5c2b2725512b377), with credit to the SWSS field, DTAG and annotation teams. Input SHA-256 is checked on each run. Local processing only. No detections redistributed. From experiments use Python 3.12 and the standard library. Keep gc4.txt beside the scripts for the inclusion check.

```
python -IB gulf_fraction.py PATH_TO_CLALL
python -IB gulf_error.py PATH_TO_CLALL
python -IB gulf_rate.py PATH_TO_CLALL
```

[GC-04 plan](gulf-fraction-plan.md) · [fixed origins](gc4.txt) · [arbitrary errors](gc5.txt) · [gradual drift](gc6.txt)

These bounds are confined to the specified observation rule. They do not test whether a whale changes depth after another whale clicks. Additional depth observations, a different prespecified history rule or timing discontinuities require a separate analysis.
