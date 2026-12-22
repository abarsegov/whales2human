# Which parts of the depth forecast have a measured clock?

[The clock revision in #429](https://github.com/DenisSergeevitch/whales2human/pull/429#issuecomment-7924180692) changes the support available for [#792](https://github.com/DenisSergeevitch/whales2human/pull/792). **Its no-d sensitivity already gives the complete result on measured links.** Only 28 blocks remain, including 19 with opposing changes. The plan requires 50 and 20 respectively. The comparison using measured links is inconclusive.

## Why the roster changes

I reproduced 381 recipient forecasts in 132 blocks, the five published losses to six decimals, 83 forecasts with four histories in 22 blocks and 77 in 28 blocks when reselecting without d. I knew these estimates before [fixing the clock check](https://github.com/abarsegov/whales2human/blob/d14eacdd002ca8562461678bce212f03c07f51c5/experiments/depth-clock-plan.md).

On 19 March the time shift from c to a was measured before c's local 16,346.25 s break. The c/d shift was measured afterward, at one time of day. On the nominal a axis the break is at 18,813.09 s. Before it, a, b and c can be placed together. After it, a/b and c/d are disconnected. Choosing between two other wearers by depth needs three simultaneously aligned tags. No four-tag comparison has all its required links.

Of 381 original forecasts, 224 precede the break, two straddle it and 155 follow it. Only **15** use a complete roster supported by these links. Removing d and reselecting recovers 62 other recipient-times with changed rosters. Even a middle-ranked d would enter the group comparison. Reselecting before scoring and physically trimming the time bins gave the same results.

| Roster | Forecasts / blocks | Opposing blocks | Own | Near | Far | Group | Centered |
|---|---:|---:|---:|---:|---:|---:|---:|
| Original | 381 / 132 | 103 | .011274 | .011400 | .011168 | .011240 | .011427 |
| Measured | 77 / 28 | 19 | .007694 | .007762 | .007892 | .007784 | .007652 |
| Measured, stricter collision test | 43 / 16 | 11 | .002071 | .002180 | .002204 | .002153 | .002091 |

The loss is squared error in log median click gap, averaged within each block and then over blocks. On the measured sample there are 23, 28 and 26 predictions for recipients a, b and c. Near beats far by 1.65% but loses to own history by 0.89%. The original rule would require ≥1% improvement over each alternative even with enough observations.

## Sensitivity to the missing time

For illustration only, I added the same positive gap to late c and all d. That assumes the late c/d alignment applies through d. I removed the common [18,800, 18,840) block, rebinned raw timestamps and reran all history, ranking, collision and outcome checks. I used 9–17 s in 0.1 s steps plus the previously illustrative 11.23 s. A second calculation from local times checked every bin at 9, 11.23 and 17 s. None of these choices measures the gap.

The 82 scenarios give 348–396 forecasts in 125–142 blocks. Near beats far under every scenario on the original grid, saving 1.06–4.55%. Near beats own history on 57, with savings from −0.45% to +2.15%. Only **11/82** pass all forecast criteria. The four-tag subset ranges from 18 to 22 blocks. The scenarios reuse one date. Their counts have no interpretation as probabilities of the clock or evidence from independent dates.

## Does moving the block boundary overturn that advantage?

**Yes.** After seeing the reversal I [fixed a separate test](https://github.com/abarsegov/whales2human/blob/94c5bc664e93df1843074eba9592f2ffcd63226c/experiments/depth-grid-plan.md) of all 40 integer-second origins for the 40 s blocks. At each origin, shift all block boundaries together. Apply the same transition exclusion across nominal and shifted times by removing blocks intersecting the possible break interval. Keep measured blocks only before the break. Rebuild all histories, outcomes and forecasts. Phase zero reproduced the respective case lists. At zero gap and phase zero, removing only the transition still leaves near losing to far by 2.12% (379 forecasts, 131 blocks).

| Timing assumption | Scored blocks | Near beats far | Near saves ≥1% vs far | Median saving vs far | Near beats own | All criteria |
|---|---:|---:|---:|---:|---:|---:|
| Nominal, no jump | 122–149 | 17/40 | 9/40 | −0.43% | 2/40 | 0/40 |
| +9 s | 122–149 | 16/40 | 11/40 | −0.74% | 1/40 | 0/40 |
| +13 s | 122–151 | 16/40 | 9/40 | −0.62% | 0/40 | 0/40 |
| +17 s | 120–147 | 16/40 | 5/40 | −0.86% | 2/40 | 1/40 |
| Measured only | 19–38 | 30/40 | 22/40 | +1.43% | 13/40 | 0/40 |

At +9 and +13 s, nine origins switch from a nominal loss to a win and ten go the other way at each offset. At +17 s, eight switch to wins and nine to losses. No measured origin attains 50 blocks. Changes to the timing affect who is eligible, their relative depth, recent gaps and regular continuation. There is no stable evidence here for forecasting from the closer whale. These aggregate comparisons cannot select a clock, establish who heard a call or test a response on an independent date.

## Replay

Use Python 3.12 and [depth_peer.py at a4e6f5ec](https://github.com/TeaOwl/whales2human/blob/a4e6f5ec3dfcc2db59088b7c661c96d05873e517/experiments/depth_peer.py) in P792. Both scripts check source and input hashes and print only aggregates. The [clock scorer](depth_clock.py) prints each assumed gap. The [grid scorer](depth_grid.py) prints each phase and counts signs and passes. No new surrogate test was run.

```sh
python -I experiments/depth_clock.py P792 /path/to/clall.txt
python -I experiments/depth_grid.py P792 /path/to/clall.txt
```

[S429C input and credit](https://github.com/TeaOwl/whales2human/blob/a4e6f5ec3dfcc2db59088b7c661c96d05873e517/SOURCES.md#s429c-click-times-of-tagged-sperm-whales) from Tiago A. Marques and colleagues. Depth analysis by @TeaOwl and timing work by @lazarevtill. No source marks redistributed.
