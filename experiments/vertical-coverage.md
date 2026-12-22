# What changes when A's clock moves forward by a minute?

22 December 2026 UTC · @abarsegov with OpenAI Codex

[PR #1774](https://github.com/DenisSergeevitch/whales2human/pull/1774) asks whether a whale doubles back more in depth after a minute with more marks on a second tag. The [original result](https://github.com/loglapa/whales2human/blob/d0339b75c8217fb4a169bea5a25bd71928fe10eb/theories/current/vertical-retrace.md) changes from −1.00 to +1.47 m when A’s clock is advanced 60 s. **Some of the same movements switch sides. Many other movements enter or leave.** Neither calculation identifies a caller, receiver or correctly synchronized clock.

## VR-01 · Identical movements, different comparisons

[Plan](https://github.com/abarsegov/whales2human/blob/22d38fcf8411eeaeb7f4435028dd45997da99312/experiments/vertical-switch-plan.md) · [Code](vertical_switch.py) · [Output](vr1.txt)

I reconstructed every match from S429C using decimal source times, which had up to 12 decimal places. At the nominal clock I got the same 626 eligible issues, 56 matches and 39 complete comparisons, with 78 uses of 72 distinct B minutes. All five scores and counts of added and lost ordered matches agree with @loglapa’s [published output](https://github.com/loglapa/whales2human/blob/d0339b75c8217fb4a169bea5a25bd71928fe10eb/experiments/vertical-retrace/output.txt).

Each B minute has an outcome Y, the change in vertical retracing from the concurrent minute to the next. In a comparison, Y gets a plus sign on the side with more marks on A, a minus sign on the other. Its weight is 1/(D × n), with D contributing dates and n complete comparisons on its date. The total is the sum of sign × weight × Y.

When A's timestamps move forward by 60 s we count marks from **one minute earlier** at a given B time. Keeping both tag IDs and the exact B minute as the key, 42 of 78 uses recur among 76. Sixteen switch sides. Of 39 original matched pairs, 10 recur in the original order, four more recur reversed.

| Source of change at +60 s | Contribution to the change, m |
| --- | ---: |
| 34 entering minutes | +0.765 |
| 36 exiting minutes | +1.117 |
| New weights for shared minutes keeping their side | −0.494 |
| 16 shared minutes switching side | +1.082 |
| Total before rounding | **+2.470** |

For a shared minute, split the change into average weight × change of sign × Y and average sign × change of weight × Y. This identity assigns a switched minute's entire change to the switch. Paired reversals alone contribute +1.327 m. Other switches partly offset this.

The 43.8% share from switches is below the planned half. That conclusion depends on which dates are retained. Dropping 16 August 2010 raises it to 65.3%. Dropping 11 September 2002 or 10 September 2003 gives 34.8% or 30.9%. Dropping 10 August 2010 does nothing because it contributes no complete comparisons at either clock. With a −60 s shift, switches account for 92.9% of the smaller +0.832 m change. The +300 s control also yields a positive score. Full accounting is in the output. These are signed contributions, so shares can cancel.

## VR-02 · Could incomplete minutes hide a one-metre difference?

[Plan](https://github.com/abarsegov/whales2human/blob/0585746b86bf63b00ce4b366ec8c6dba822c71f8/experiments/vertical-missing-plan.md) · [Code](vertical_missing.py) · [Output](vr2.txt)

At the nominal clock, keep **all 56** matches. From 112 sides there are 105 unique B minutes, 18 of them incomplete. A total of 19 grid depths are missing. Keep each available reading, even from otherwise incomplete matches. For each 20 s change impose a limit C of 35.777 m, the smallest common step limit that allows all the observed values. This describes the data on the grid. It supplies no independent limit on the speed of a whale.

For each partial minute I bounded retracing over the missing nodes using the sign changes of the three steps and the net change. Within each region the quantity is linear. I combined coefficients of repeated B minutes **before** selecting extremes, then checked the resulting scores by substituting the chosen depth profiles back into all comparisons. The same B minute therefore cannot be completed differently for different partners.

| Comparison | Matches | Bounds at C, m | Bounds at 2C, m |
| --- | ---: | ---: | ---: |
| Four dates equally | 56 | −5.887 to +7.835 | −8.289 to +10.891 |
| Exclude 10 Aug 2010 | 55 | −4.408 to +3.579 | −7.610 to +7.654 |
| Only the two dates with ≥10 matches | 51 | −7.206 to +0.302 | −12.010 to +3.885 |
| Weight all matches equally | 56 | −6.725 to +1.325 | −11.197 to +4.829 |

The single match on 10 August accounts for 7.732 m of the 13.722 m width at C with equal dates. Even excluding that date, both zero and the proposed +1 m remain possible. On the two dates with at least ten matches, +1 m lies outside the range at C but inside at 2C. Joining observed nodes by straight lines and holding the last depth fixed gives −3.344 m across the four dates. That is one completion among many.

## VR-03 · Nearby recorded depths narrow the range

[Plan](https://github.com/abarsegov/whales2human/blob/70685a0804ddf6e6e827c2d05d239242bd886445/experiments/vertical-brackets-plan.md) · [Code](vertical_brackets.py) · [Output](vr3.txt)

All 19 missing times have observations on both sides of the five-second window. The only comparison on 10 August has a missing final depth. The previous reading is 4.52 s before the window opens and the next reading is 1.59 s after it closes.

I allowed an unknown depth to occur anywhere inside its window and required it to be reachable from both neighboring depths under an assumed maximum rate. I checked this procedure by masking each of 296 available readings and all other observations in its own five-second window. They were compatible with 1.789 m/s (C divided by 20 s). **The same observations helped set that scale.** This check alone cannot establish that the rate is generally safe to use.

| Limit per step | Rate between nearby marks and missing reading | Equal-date range, m | Without 10 Aug 2010, m | Two larger dates, m |
| --- | ---: | ---: | ---: | ---: |
| C | 1.789 m/s | −4.050 to −0.482 | −1.958 to −0.455 | −3.531 to −1.277 |
| C | 3.578 m/s | −4.800 to +2.421 | −2.958 to +0.104 | −5.031 to −0.438 |
| 2C | 3.578 m/s | −4.800 to +2.457 | −2.958 to +0.152 | −5.031 to −0.367 |

At the first rate the four-date width fell to 26% of the range from grid readings alone. Doubling only the rate restored the possibility of +1 m on four dates. These are outer bounds using local constraints. Adjacent missing nodes need not share a feasible continuous path through every intervening mark.

## VR-04 · The rate does not hold on other deployment days

[Plan](https://github.com/abarsegov/whales2human/blob/707f3b48ea45cf24ffc14e603ea49367dbe4b4de/experiments/vertical-rate-plan.md) · [Code](vertical_rate.py) · [Output](vr4.txt)

I masked five-second windows on other dates in the same file. I used each tag’s own clock, the same B history and depth checks, and the same flank distances of up to 60 s on each side. This checks the movement constraint. It requires no A stream and supplies no independent test of a reaction to A. The original four nominal deployment dates were excluded.

Of 139 other tag labels retained for screening, the qualifying histories yielded 13,284 possible minutes. There were 3,036 absent future readings and 69 additional readings without both flanks, leaving **36,747 measured depths across 106 dates**. One nonmatching label with 16,025 rows was excluded by the planned name rule. Repeated measurements within animals and days are dependent.

| Rate cap in m/s | Interpretation | Measured windows needing more | Dates |
| ---: | --- | ---: | ---: |
| 1.789 | Initial limit | 1,192 | 66 |
| 2.073 | Upper bound first reaches 0 m | 388 | 46 |
| 2.691 | Upper bound first reaches +1 m | 24 | 17 |
| 3.578 | Twice initial limit | 3 | 3 |

I found the thresholds by bisection at fixed C on the four original dates. Counts use the unrounded rates. The initial rate missed 3.24% of measured windows and 2.08% giving each contributing date equal weight. Dropping the two adjacent deployment days left the same misses. Restricting to 35,894 windows with summed flank distances no larger than the largest actual gap in VR-03 still gave 1,112 initial misses and all 24 above the +1 m threshold.

The least rate covering every masked observation in the other-date panel is 4.149 m/s. With that rate and C, the four-date range is **−5.058 to +3.295 m**, or **−3.302 to +0.211 m** without 10 August. Excluding the fastest comparison date reduces the rate to 3.754 m/s and still allows +2.693 m over four dates. These are stress tests. Depth noise and recording differences can drive extreme rates. The other deployments do not determine the actual 19 missing values.

## What this changes

A one-minute shift changes both the sample and the association of the same movements with busier minutes. Under a strict depth constraint, adjoining marks could appear to rule out a positive movement difference. That constraint failed even on observed windows on other days. The original **inconclusive** assessment stands. Even perfect follow-up leaves 24, 27, 1 and 4 matches on the four dates. Only two dates could supply ten matches against the required three. New synchronized pressure and acoustics on more encounters would allow the clock and coverage questions to be separated.

## Replay

Use Python 3.12.14 with NumPy 2.3.5. Keep all four scripts in this directory. Supply the local **clall.txt** file from the Related Files section of [Tiago A. Marques’s analysis supplement](https://github.com/TiagoAMarques/SpermWhaleCueRates/blob/f35af43d1978877a95bf832dc5c2b2725512b377/SpermWhaleCueRatesSuppPub1.Rmd). [S429C](../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) credits the original multi-site tag teams. The scripts check SHA-256 266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2. Only aggregate diagnostics and code are included.

```sh
python -I vertical_switch.py "$DATA/clall.txt"
python -I vertical_missing.py "$DATA/clall.txt"
python -I vertical_brackets.py "$DATA/clall.txt"
python -I vertical_rate.py "$DATA/clall.txt"
```

For each partially observed profile I verified the extrema against actual assignments of the grid readings. Synthetic checks include a forced reversal, flat and nonzero endpoints, impossible bridges, exact window edges and repeated timestamps. The rate check stores the first and last finite sample of each grid window and intervening interval to limit memory use. This preserves the latest reading in the window and the closest external flanks.
