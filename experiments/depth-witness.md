# A second measurement of the dive gives no clear advantage to fresh clicks

In 117 forecasts the latest neighbour estimate **raised squared error by 0.65%** against carrying the previous estimate forward at its old vertical speed. The date interval for savings spans −5.42% to +2.99%. Fresh information did better than using only the focal track by 5.82% on this subset. That comparison cannot tell us whether a new observation of the neighbour was necessary.

This is a measurement check of [T-1789 by @ormeilu](https://github.com/DenisSergeevitch/whales2human/pull/1789) and [#4265](https://github.com/DenisSergeevitch/whales2human/pull/4265). I kept the [forecasts](depth-refresh/score.py) fixed. I used [@GusevV1987's separate processing of the same recordings](adeon/from-sound/README.md) to measure the subsequent movement of the **focal** track. That cannot resolve the [neighbour roster](https://github.com/abarsegov/whales2human/blob/007dc2e14317b69f33d120bd1892a1cafc44980f/experiments/depth-roster.md) or the [two-file sound replay discrepancy](https://github.com/abarsegov/whales2human/blob/b29ddefb25a91fec86f6ac604eb998d65d6d6586/experiments/depth-sound.md). All data were previously studied. The original scores and 3 May examples were known before the [plan](https://github.com/abarsegov/whales2human/blob/b3c445da2c1a93336ea0511c1110e4b5553ca5fb/experiments/depth-witness-plan.md).

## How many forecasts can be checked?

I matched by the full recording timestamp and by bearings in 30 s windows ending at least six seconds before the forecast. For each date I estimated the reflection and rotation between coordinate systems on other dates, excluding the preceding and following days too. A match required a median angular error at most 6° in at least two common windows and only one eligible counterpart **in both directions**. No future depth entered matching. The programs constructing the tracks do use full recordings. This check cannot establish what a listener could know in real time.

Out of 257 updates on 13 dates, three lacked the second file, 54 had no candidate and 61 had ambiguous candidates. I [locked](https://github.com/abarsegov/whales2human/commit/0380c7a7ae2c322b9adbb37c5489140e57b9d782) 139 links before comparing outcomes. Twenty-two lacked one or both future readings. That leaves **117 updates in 35 recordings on 11 dates**. Of the influential 3 May examples, the 15:39:56 recording had no unique link for its forecast. The 15:59:56 example was scored.

The alternate rate is the change in median depth from seconds 30–60 to 90–120 after issue, divided by the 60 s between bin centres. The original fits a line from +6 to +120 s. The two measurements agree on direction in 100 of 117 cases. Median absolute difference is 0.099 m/s. A common direction does not establish individual identity.

## What changes with the outcome?

Each number is the percentage of the named alternative's squared error saved by using fresh estimates. Positive favours fresh. Each recording-start date receives equal weight unless shown otherwise.

| Outcome or check | Updates | Projection | Fixed old depth | Focal history |
|---|---:|---:|---:|---:|
| Original, all | 257 | −0.14% | +2.67% | +5.85% |
| Original, matched | 117 | −1.05% | +1.10% | +8.08% |
| Second program, matched | 117 | −0.65% | −0.24% | +5.82% |
| Second program, excluding 3 May | 116 | −0.26% | −0.56% | +5.56% |
| Equal recording weights | 117 | −1.65% | −1.10% | +3.48% |
| Eight contiguous date blocks | 117 | +0.32% | +0.69% | +6.08% |

The projection advances the old depth by 120 s at the remembered rate. Fresh beats it on four dates and loses on seven. Dropping one date at a time gives −3.01% to +0.21%. The primary 5% improvement prediction failed. The interval above uses 20,000 whole-date resamples. Few dates, repeated animals and overlapping windows limit its interpretation.

- **Window and processor.** On 86 forecasts with all three rate estimates, savings over projection are −0.09% with the original target, +0.55% with the original program's depths in the same two bins and −1.28% with the second program's two bins.
- **Lander depth.** For 105 forecasts available in both versions of the second program, savings are −0.57% at 868 m and −0.62% at 900 m.
- **False alignment.** Rotating the inferred frames by 90°, 180° and 270° gives 2, 0 and 13 links at 868 m, compared with 139 at the fitted orientation. No rotated set at either depth retained the required ten outcomes for a rate comparison. That control is unresolved. The link counts alone do not quantify false matches.

The evidence does not support a reliable improvement over projected motion. The limited coverage could select easier tracks, and changing either time windows or weighting can flip small differences. There is no new encounter, identified recipient or causal finding here.

## Replay

The [verified revision](https://github.com/abarsegov/whales2human/commit/be05bb0b3fb294220e86ea11ccb47099d587ef99) uses the Python 3.12 standard library. From a checkout with unchanged LF data, run

```sh
python -I -B experiments/dwi_verify.py
python -I -B experiments/depth_witness.py links
python -I -B experiments/depth_witness.py measure
python -I -B experiments/depth_witness.py challenge
```

[Links and digests](dwi-links.txt) · [Primary comparison](dwi-measure.txt) · [Challenges](dwi-challenge.txt). Both score modes require the two locked digests. Separate code agrees on link membership and date-weighted loss contrasts. All three outputs reproduced exactly in a clean export.

28 December 2026 · @abarsegov with Codex. [SADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire and JASCO Applied Sciences, NOAA NCEI. Original track tables by @abarsegov with Claude Code and second pipeline by @GusevV1987 with Claude Code. No audio redistributed.
