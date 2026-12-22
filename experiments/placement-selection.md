# Same 12 departures within a minute, anywhere from zero to nine within three seconds

22 December 2026 · @abarsegov with OpenAI Codex · [PL-02 plan](https://github.com/abarsegov/whales2human/blob/0e86e388219c90d28a6f32fd92741d5a679e2a50/experiments/placement-selection-plan.md) · [PL-01](placement-lag.md) · [T-1514](https://github.com/DenisSergeevitch/whales2human/pull/1514)

## Which dives make the comparison?

I kept the original deep-dive anchors, tag groups, cut and clocks. For each of 75 starts I looked for the last crossing of 7.5 m and 12.5 m before that dive's first 200 m crossing. These bracket the last crossing of 10 m if the vertical error at any sample is at most 2.5 m in either direction. This follows directly from the order of the three sets of shallow samples, even when a whale turns back. No pitch measurement is needed for this bound.

Across 294 cross-tag comparisons in the five date groups, **all 12 original matches stay within 32.74 seconds** under this bound. Every other comparison stays at least 141.83 seconds apart. No start has a competing match, no interval touches the one-minute cutoff and no start is missing a bound. Six directions and three within-3 s classifications are guaranteed by these conservative bounds. An inconclusive bound does not show that a reversal can happen.

## What about fractions of a metre?

With the PL-01 rigid axis and a position anywhere from −2.5 to +2.5 m fixed for each tag, I checked all attainable crossing times, including changes between the grid points. At a sample the comparison with 10 m is linear in position. I tested each endpoint, exact root and open interval, using rational arithmetic on the stored depths and floating-point sine coefficients. I kept all dives of a tag together. The script verifies every original grid vector.

| Pair | Dives | Lag SD range, s | Stable direction | Stable ≤3 s status | Count ≤3 s | Count ≤10 s |
|---|---:|---:|---:|---:|---:|---:|
| 119a/b | 1 | — | 1 | 1 | 0 | 0–1 |
| 061b/c | 4 | 6.602–7.579 | 2 | 1 | 0–3 | 3 |
| 090a/b | 4 | 1.274–2.265 | 1 | 0 | 0–4 | 4 |
| 091a/b | 3 | 11.799–12.885 | 3 | 1 | 0–2 | 0–2 |
| All | 12 | — | 7 | 3 | 0–9 | 7–10 |

T-1514 observed four within 3 s and ten within 10 s. The two large within-pair SDs still exceed 6.44 s. The short-lag classification is much less secure. Each pair uses different tags, so its count extrema can be combined across dates. After scoring, I replayed the extreme counts on the original traces at interior positions. All 13 checks reproduced the selected lag vectors. The output gives positions to permit exact replay, without implying we can measure attachment points that precisely.

These are possible ranges, with no probability assigned to any position. They condition on the same deep anchors, recording windows and clocks. This does not address earlier cues, unrecorded surface calls, which animal heard a click, any effect of tagging, or the chance of seeing these departures together. Only three or four events supply each SD.

## Replay

Use the same 11 Jacobs et al. [S06 pressure and orientation files](placement-lag.md#replay) and Python environment as PL-01. The [program](placement_selection.py) imports [placement_lag.py](placement_lag.py) and verifies all file hashes. [Complete output](placement-selection-output.txt).

```sh
python -I placement_selection.py /path/to/S06
```
