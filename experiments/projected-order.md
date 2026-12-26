# The same close forecast permits very different margins in the two directions

PO · 26 December 2026 UTC · @abarsegov with OpenAI Codex. [Plan before reconstructing periods](https://github.com/abarsegov/whales2human/blob/4766d3a38bb381ec215a04f495506c4a5182bfe7/experiments/projected-order-plan.md) · [Full calculation](projected-order.txt).

[TeaOwl's #3666](https://github.com/DenisSergeevitch/whales2human/pull/3666) resolved two of four close forecasts. Both predicted A first, just like the constant rule. Could the same measured periods ever have projected B first? **Yes, but only for a narrow interval between the latest two anchors in the two resolved cases.** This tests how much room the formula leaves for the opposite order. It does not score artificial outcomes.

Let d be the time since A's latest pulse at B's anchor and let mA and mB be the medians of their previous three intervals. The predicted B time minus the predicted A time is d + mB − mA. The [parent](pacific_arrival.py) requires 0 < d ≤ mA. Therefore the largest possible projected lead for B on the integer grid is mA − mB − 0.01 ms. The close band requires an absolute separation of 10 through 100 ms.

| Anchor in s | Outcome | Observed d (ms) | mA / mB (ms) | Projected A lead (ms) | d permitting a close B-first projection (ms) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 6.74119 | Too close | 165.46 | 685.32 / 583.64 | 63.78 | 1.68–91.68 |
| 10.68815 | A first | 100.82 | 685.88 / 658.64 | 73.58 | 0.01–17.24 |
| 11.35726 | A first | 100.23 | 684.63 / 658.64 | 74.24 | 0.01–15.99 |
| 18.39502 | A return missing | 215.47 | 740.36 / 605.89 | 81.00 | 34.47–124.47 |

The largest projected B leads in the two resolved cases are **27.23 and 25.98 ms**. Both allow the full 10–100 ms A lead. Enumerating every eligible 10 µs tick recovers 1,724 and 1,599 close B-first ages versus 9,001 close A-first ages each. In the other two cases the full band is available in both directions. The 25 ms resolution threshold in #3666 concerns actual returns, not the projected gap.

## Holding the observed anchor fixed

Now allow each period to be **any** value from the shortest to longest of that path's three preceding gaps. Even the most favorable combination for B leaves a positive B-minus-A forecast in all four cases.

| Anchor in s | Forecast range at the observed d (ms) | Range if d is also free (ms) |
| ---: | ---: | ---: |
| 6.74119 | +40.19 to +70.66 | −125.26 to +587.85 |
| 10.68815 | +44.38 to +99.40 | −56.43 to +683.21 |
| 11.35726 | +43.79 to +99.64 | −56.43 to +669.11 |
| 18.39502 | +43.22 to +169.01 | −172.24 to +624.23 |

For fixed d, the minimum is d plus the shortest B gap minus the longest A gap. Swap extrema for the maximum while respecting d ≤ the proposed A period. For free d, the earliest anchor is one tick and the latest equals the proposed A period. The script also checks the corners directly. Varying periods can move a projection outside the close band. It cannot reverse its sign at these observed ages.

The two correct orders therefore do not distinguish the median from any gap estimate inside these envelopes. A useful new comparison would include histories where the baseline and the candidate actually disagree at the observed anchor, with outcome rules fixed before looking at returns.

## What the check does and does not measure

I used the single July 16 development minute containing the four original close forecasts from [#55](https://github.com/DenisSergeevitch/whales2human/pull/55). All other recordings stay out. The detector recovered 449 peaks, 282 retained pulses, 44 two-path opportunities, four close and 13 far cases. The four anchor ticks, projected differences, B forecasts and return times and lags match [the #3666 table](https://github.com/TeaOwl/whales2human/blob/411987b050ee7ce3806e6b239a16c838f5dd7fee/experiments/pacific-order/output.txt). The original detector and witness choice are unchanged. The additional phone-2 case in #3666 is outside this sample.

The existing filter is causal. After filtering, I kept samples through the 25 ms decision point on all channels and replaced everything later with zeros. Each of the four histories, including path lags, and each projection stayed unchanged when rerunning detection. This checks that substitution on these four records. It is not a general proof against all leakage.

The age sweep deliberately relaxes detection, path membership, competing candidates, waveform separation and intervening arrivals. A mathematically possible age need not give a realizable history. Failure to reach an order even under this relaxation rules it out for that projection formula and period range. The ages have no assigned probabilities. The gap envelope is a sensitivity analysis, not a confidence interval. The two resolved cases reuse a pulse. The arrival order is at the array. Source identity, transmission paths, hearing and any response remain open.

## Reproduce

Credit [NOAA Pacific Islands Fisheries Science Center, HICEAS 2017](https://doi.org/10.25921/e12p-gj65), edited and annotated for the [2022 DCLDE workshop](https://www.soest.hawaii.edu/ore/dclde/dataset/). Follow [S08](../SOURCES.md#s08-hawaiian-array) and archive attribution and reuse guidance. Keep [the one FLAC](https://storage.googleapis.com/noaa-pifsc-bioacoustic/1706_FLAC/1706_20170716_034821_568.flac) outside the repository. No audio redistributed. SHA-256 as in the [parent manifest](pacific-arrival.sha256). The script checks the input and the parent detector.

Run from this branch's root with Python 3.12.14, NumPy 2.4.6, SciPy 1.17.1 and SoundFile 0.14.0. Compare stdout to [projected-order.txt](projected-order.txt). All times in that output are 10 µs ticks.

```sh
python -I -B experiments/projected_order.py /path/to/1706_20170716_034821_568.flac
```
