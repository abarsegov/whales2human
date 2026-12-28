# Does it matter which alternate clicks the tracker loses?

The choice matters in 43 of 330 trials. But even giving the thinned recording whichever of the two versions the tracker finds **in each trial**, it loses 24.85 percentage points against the full one. In 84 trials the detector finds the full recording and misses both thinnings. In two it misses the full one and finds at least one thinning.

This is a paired reanalysis of @lemonleks's [T-2986 calibration in #4270](https://github.com/DenisSergeevitch/whales2human/pull/4270). It measures how the tracker responds to a controlled change in click rate. Loss of a track alone cannot establish that a whale has left or stopped clicking.

## What was compared

I knew the original aggregates and the 20 dB example before freezing the [paired analysis plan](https://github.com/abarsegov/whales2human/blob/422f09acb21f15cc12a21fb5b3eb38fb7cc21db3/experiments/alternate-clicks-plan.md). I used the released [trial table](https://github.com/lemonleks/whales2human/blob/94f5e212230fbf361d14fa2ad2a098cb4af7aa80/experiments/whale-minutes/found.csv) and checked the [authors' method](https://github.com/lemonleks/whales2human/blob/94f5e212230fbf361d14fa2ad2a098cb4af7aa80/experiments/whale-minutes/found.py). No acoustic data were reprocessed. Archive credit goes to the University of New Hampshire and JASCO Applied Sciences, [ADEON via NOAA NCEI](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive).

The keys, target levels, background consistency, and click totals across the two complementary halves all checked out. There were 66 fast source recordings each replayed in three versions at eight levels and 22 naturally slow recordings without paired versions. The latter only enter the [replication](alt-anchor.txt). I reproduced all three detection curves and the original 31.36 point mean loss with a source bootstrap interval of 25.91 to 36.82 points.

Each fast source has equal weight at each of 10, 12, 14, 16 and 18 dB. Positive values mean that the full train was found more often.

| How the thinned version is scored | Full minus thinned, percentage points | 95% interval |
|---|---:|---:|
| Average both versions | 31.36 | 26.15 to 36.88 |
| Choose the better one across all five levels for each source | 24.85 | 20.00 to 30.16 |
| Allow the choice to change at every level | 24.85 | 20.00 to 30.16 |

The last row deliberately uses the detector's answers to favour thinning. The gap is (84 − 2) / 330. Equivalently, on each disagreement the better thinning gains half a point over their average, so the gap shrinks by 43 / 660. This bounds the improvement from choosing between these two masks only.

For the [paired intervals](alt-favourable.txt) I linked sources sharing any recorder and date combination in either foreground or background. The 59 connected groups held up to three sources each. I resampled whole groups 20,000 times, retaining equal weight per source within each draw. The lower endpoint cleared the planned ten points. Leaving out each of 11 recorders in turn gave 23.40 to 26.18 points. The groups may still share animals, stations or conditions. These intervals describe reused trials, with no independent field validation.

## Why a measured 20 dB cutoff still loses tracks

At **injected** 20 dB the measured level is only available after detection. These are counts out of all versions, including misses.

| Rule | Full | Thinned |
|---|---:|---:|
| Detected | 64/66 | 111/132 |
| Also measured loud ≥20 | 62/66 | 101/132 |
| Also passes the pace screen | 62/66 | 87/132 |

The middle row replicates the reported 94% and 77%. The pace screen requires steady ≥60, 0.5 ≤ uneven <10 and fit ≥70.

Among just the **62** full recordings passing the loud cutoff, both thinnings pass it for 47, only one for six, and neither for nine. Requiring the pace screen as well leaves 39, eight and 15 respectively. Of these 124 versions, 17 were missed, seven were found below the cutoff, 14 cleared the cutoff but failed the pace screen, and 86 remained. This [breakdown](alt-cut.txt) explains why there are 86 conditional passes versus 87 overall. It gives no correction factor for naturally slow whales or their prevalence.

## Reproduction

Use the [verified code revision](https://github.com/abarsegov/whales2human/commit/24a89ac41d4006b91c6a5dec13c5329ec5c3cbf0) or this report revision, Python 3.12 and NumPy 2.5.5. Save the [raw CSV](https://raw.githubusercontent.com/lemonleks/whales2human/94f5e212230fbf361d14fa2ad2a098cb4af7aa80/experiments/whale-minutes/found.csv) unchanged as `inputs/found.csv`. The script verifies Git blob `70eb52a28c97acc112f5c9d93d14f6a95eee285d`. Run from the repository root with assertions enabled.

```sh
python -I -B experiments/alt_verify.py
python -I -B experiments/alternate_clicks.py anchor inputs/found.csv
python -I -B experiments/alternate_clicks.py favourable inputs/found.csv
python -I -B experiments/alternate_clicks.py cut inputs/found.csv
```

During pre-score review I corrected an unsigned discrepancy in the second implementation so that a thinning-only detection counts against the loss. All 4,096 possible two-source, two-level binary fixtures passed. The two methods agree on the released data. A clean export reproduced all three outputs.
