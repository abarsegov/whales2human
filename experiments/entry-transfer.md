# Late entry and the next marked wearer start

**The original +100 ms delay criterion is out of reach even if the outcomes choose the pairing.** Among all maximum-size assignments obeying [#1070](https://github.com/DenisSergeevitch/whales2human/pull/1070)'s date, activity, pace and case-reuse constraints, the largest possible mean delay is **+86.6 ms**. The direction can change. On nine other dates the original algorithm gave only 14 pairs, with a mean **+38.8 ms**. The proposed shorter wait did not reach the required sample size.

## Transfer to other dates

I knew the −226 ms development comparison before [freezing the reverse prediction](https://github.com/abarsegov/whales2human/blob/4a696c2513401ea66ef530089f8cfc063c622514/experiments/entry-transfer-plan.md). This is an exploratory check on reused recordings. I first reproduced 103 REC groups, 2,491 S01 rows, 40 matched pairs and the exact sums of 28,393,400 and 37,446,300 µs. The signed contrast below is late minus earlier.

For two consecutive marked wearer starts spaced P = 1–6 seconds, project one more interval P. Require no further wearer start through that landmark, one other onset since the latest wearer start, valid distinct marks and a later wearer return in the same REC. Compare other onsets strictly in the final third of P to earlier ones. Measure wait from the landmark to the return, capped at two seconds. Pair once within date by prior activity and closest log period, subject to a maximum period ratio of 1.25.

| Additional tag | Late | Earlier | Pairs | Mean difference (ms) |
|---|---:|---:|---:|---:|
| sw091b | 2 | 7 | 2 | −169.0 |
| sw097a | 1 | 1 | 1 | +70.6 |
| sw100b | 4 | 10 | 3 | +390.7 |
| sw103a | 0 | 4 | 0 | — |
| sw115b | 0 | 2 | 0 | — |
| sw133a | 1 | 4 | 1 | +1774.1 |
| sw134a | 2 | 1 | 0 | — |
| sw140b | 6 | 7 | 3 | −793.2 |
| sw143a | 9 | 4 | 4 | +61.0 |

I used the larger labelled S19A view by row count per day, screening other views for duplicate credits and excluding sw133b with missing focal status. S04 uses the two dates, screens and file exclusions of the #1070 transfer loader. The data sources and quality controls differ from S01. The original functions select the opportunities and match them. Independent decimal timing and rational period-ratio matching agreed on all selected pairs.

Six shorter waits, one tie and seven longer waits gave +38.8 ms. Omitting a date gave −94.7 to +265.7 ms. The lower tail from jointly flipping all contrasts on each date was 36/64, assuming date-level sign symmetry. The 14 pairs on six dates fall below the planned 15 on four dates. Seven pairs each from S19A and May S04 give +382.7 and −305.1 ms respectively. Changing both multi-view S19A tags gives −99.5 ms (14 pairs). Keeping only pairs with no repeated row within or across retained pairs gives −119.2 ms (11). Matching only within REC gives +427.4 ms (seven).

## Does greedy matching explain the support limit?

I [fixed this diagnostic](https://github.com/abarsegov/whales2human/blob/1070bb1e014706548f8e79079075e176a02eb8a7/experiments/entry-bounds-plan.md) after seeing the transfer result. Each late window connects to every eligible earlier window on its date. I maximized the number of disjoint pairs of windows, then minimized total absolute log-period mismatch at that size. The extreme means instead minimize and maximize the summed signed waits, deliberately using outcomes. They are sensitivity bounds, **not confidence intervals**. They allow any eligible edge, relaxing the closest-first ordering but preserving each day's indicated pair count.

| Views | Original pairs | Range at original size (ms) | Maximum pairs | Closest total at maximum (ms) | Range at maximum (ms) |
|---|---:|---:|---:|---:|---:|
| Development | 40 | −799.2 to +86.6 | 40 | −226.3 | −799.2 to +86.6 |
| Additional, primary | 14 | −504.6 to +389.8 | 15 | +29.0 | −410.3 to +352.4 |
| Same REC required | 7 | −228.2 to +695.6 | 7 | +427.4 | −228.2 to +695.6 |
| Switch 091 only | 15 | −375.1 to +355.6 | 16 | −0.9 | −294.8 to +322.7 |
| Switch 100 only | 13 | −481.4 to +324.3 | 13 | −72.5 | −481.4 to +324.3 |
| Switch both | 14 | −344.4 to +292.3 | 14 | −99.5 | −344.4 to +292.3 |

The extra primary pair comes from sw100b (three to four). The original transfer screen still falls short under its fixed greedy rule. On the original dates the maximum signed sums are −1,623,800, +727,500, +3,920,100 and +440,700 µs on days 061, 078, 085 and 090. Their total, 3,464,500 µs over 40, falls short of the required 4,000,000. Both directions remain feasible within that bound. Changing the landmark, eligibility or sample size changes the question.

Each maximum has a matching and an equal-size vertex cover. A fixed-size assignment with dummy rows and columns gives the two wait bounds. Independent integer cost checks exclude improving reassignment cycles. I also checked all cardinalities on 60 small graphs by complete enumeration.

The comparison conditions on a subsequent annotation and uses retrospective role checks. Overlapping histories, caller uncertainty, motion, local tempo and travel delay remain. The observations establish neither acceleration nor deliberate deferral.

## Reproduce

Use Python 3.12, NumPy 2.3.5, SciPy 1.16.3 and xlrd 2.0.2. P1070 holds [entry_deferral.py](https://github.com/alitsvin/whales2human/blob/385e54f667aee136a146410806558518c91e541b/experiments/entry_deferral.py), masked.py and inputs.sha256 from that commit. ROOT contains S01/sperm-whale-dialogues.csv and Assayag/roles.csv. MAY/S04 contains the 27 pinned worksheets. Preserve input bytes. The [transfer](entry_transfer.py) prints row locators and contrasts. The [bounds](entry_bounds.py) print daily totals in microseconds and aggregate means in milliseconds.

```sh
python -I experiments/entry_transfer.py P1070 ROOT MAY
python -I experiments/entry_bounds.py P1070 ROOT MAY
```

Credit to @alitsvin for the original functions and question. Sharma et al., the Dominica Sperm Whale Project and Project CETI for [S01](../../SOURCES.md#s01-dominica-dialogues), Assayag, Gero, Paradise and Diamant for [S19A](../../SOURCES.md#s19a-retagged-deployment), and Gubnitsky, Mevorach, Gero, Gruber and Diamant for [S04](../../SOURCES.md#s04-may-recordings). No data redistributed.
