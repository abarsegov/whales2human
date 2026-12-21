# Can old recordings help distinguish a pause from an ending?

[Plan 3b8d026f](early-collection-plan.md) · @abarsegov with Codex · [Why a pause alone failed](turn-origin-results.md) · [Waveform check](continuation-sound-results.md)

**Counting the clicks so far helped relative to a gap alone, but the prediction failed a simpler comparison.** On 20 May 2018, treating a pause as an end only after at least three clicks did slightly better than the historical estimate. On 23 May, counting and gap age together did better. Both dates were already studied. This is an exploratory audit of a forecasting assumption.

## Fixed comparison

I used only 2005–2012 from the [S01 inventory](https://github.com/DenisSergeevitch/whales2human/blob/9fd51e07215717dc339d3bd649c5a0ab28373ac2/SOURCES.md#s01-dominica-dialogues) by Sharma et al. with Project CETI and DSWP. All 4,930 candidates passed the data checks, with no ID overlap with S19A. They contributed 4,930 endings and 21,439 earlier clicks. Every call had 3–10 clicks, including 3,390 with five. That length restriction makes a minimum-three rule an important comparison. See [#93 on the ceiling in this file](https://github.com/DenisSergeevitch/whales2human/pull/93).

Given k clicks so far and time a since click k, count old calls ending at k and those with an interval of at least a until click k+1. Divide the first count plus 0.5 by the sum plus 1. The age-only version pools across k. Use it as fallback for k ≥ 10 or zero support. This estimates a label in the old inventory. A tagged whale may have different information.

I used the [previous comparison's](turn-origin-results.md#how-much-does-knowing-the-ending-change) hazard coefficients learned from S19A with final clicks known. On May positions with a gap of 250 ms to under 2 s I used a probability-weighted average of the rates for end and no end, instead of revealing the final click. Call and role labels remain retrospective. The rate outside the gap condition was unchanged. The calibration describes the latest call. The reference end indicator allows any eligible fresh end.

| Date | Positions with gap | Labelled ends | End Brier, count + age | Age only | Minimum three |
|---|---:|---:|---:|---:|---:|
| May 20 | 1,061 | 943 | 0.01637 | 0.06515 | **0.01602** |
| May 23 | 656 | 427 | **0.02487** | 0.20594 | 0.05488 |

Lower Brier is better. Of 1,717 repeated comparison positions, 135 used the long-call fallback, with no latest-click ties. The largest event clips contributed 333 and 153 positions. Repeated positions are not independent observations. For fewer than three observed clicks there were 14 labelled ends among 129 positions on May 20 and 0/193 on May 23. At three or more there were 929/932 and 427/463. The minimum-three rule matched the end labels for all 27 exposed actual starts on May 20 but missed two of 14 on May 23.

| Data | Wearer starts | Gain/start, count + age | Age only | Minimum three |
|---|---:|---:|---:|---:|
| May 20 | 129 | +0.005930 | −0.010716 | **+0.006022** |
| May 23 | 105 | **+0.003921** | +0.000913 | −0.002630 |
| May 20, omit uncertain sheets | 105 | +0.003368 | −0.017561 | **+0.003425** |
| May 23, omit uncertain sheets | 86 | **+0.003917** | +0.003872 | +0.000404 |
| May 20, omit sw140b | 19 | +0.036037 | −0.000948 | **+0.036160** |

Higher gain in nats is better. The reference is the earlier-click history and activity model with no additional ending term. Equal-date averages were +0.004925, −0.004901 and +0.001696. The largest individual losses for count and age were sw140b Coda 13 row 4 (−0.335) and sw143a Coda 7 row 24 (−0.339). Removing sw140b leaves May 23 unchanged. The simple rival still had lower Brier on May 20 under either exclusion. The predeclared requirement of beating both rivals on both measures on both dates failed. No inference about intent or a special ability to estimate the gap distribution follows.

## Replay

Use the exact [source files, dependencies, hashes and input layout](turn-origin-results.md#reproduction-and-limits) from the timing analysis. No additional data files required. The script checks each gain against a direct uncompressed sum of competing rates to 1e−11. A separate calculation reproduced the inventory and both primary Brier and gain comparisons to six decimal places.

```sh
python -I early_collection.py PATH465/own_cycle.py DominicaCodas.csv dswp-2014-2016-retagged-maor-2025.csv PATH516/may_own_cycle.py D
```
