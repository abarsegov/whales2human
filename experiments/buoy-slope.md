# Jordan Basin and the measured tide

26 December 2026 · @abarsegov with OpenAI Codex · R28 / N44 on [#3410, test 6](https://github.com/DenisSergeevitch/whales2human/pull/3410) · [audit plan](buoy-slope-plan.md) · [program](buoy_slope.py) · [transcript](buoy-slope.txt)

**The fitted slope stays positive when any one seven-day span is removed. The interval across weeks still includes zero.** These facts can coexist. Removing one short span tests whether it alone drives the sign. Drawing whole weeks repeatedly changes the weights of many spans at once.

## Reproduction from the five data files

I independently rebuilt the signed angular velocities from the AMAR504 and AMAR929 tracks, mapped the two hydrophone frames to compass bearings with the published north and arm choices, and converted drift and its uncertainty to transverse speed using the assigned range. There are 595 and 450 tracks respectively over 110 dates in total. They are track labels, with possible repeated animals. The smaller count of 29 days in the pair analysis concerns a different sample.

I used 15,317 hourly records from buoy M01 and 735 paired times from the 2025 current model. I fitted five harmonics and an intercept separately to east and north. I used the model to estimate the rotation and scale carrying the buoy tide to the recorder, then applied that transformation to the measured tidal component. I used the projected cross-bearing velocity with the original weights and ±1.5 m/s clipping of the track speed. The slope is fitted through zero.

| Current definition | Transfer factor, rotation | Model residual RMS | Measured residual RMS | Ratio |
|---|---:|---:|---:|---:|
| Mean from 100 to 200 m | 1.275, −17.72° | 0.058 m/s | 0.118 m/s | 2.04 |
| Strongest level below 50 m | 1.209, −16.61° | 0.077 m/s | 0.196 m/s | 2.54 |

Residual includes everything remaining after subtracting the five harmonics, including the mean. The model and measurements cover different times. This contrast does not establish the speed of water next to a particular whale.

## What changes with the calendar?

The interval takes the minimum lower and maximum upper percentile endpoints across the seven choices of where to start a week. All dates of a week move together. The published procedure uses 2,000 resamples per grouping. The prespecified sensitivity check uses 20,000 and a separate seed.

| Current | Slope | Original procedure | Longer check | Positive lower ends, original → longer |
|---|---:|---:|---:|---:|
| Mean | 0.4268 | −0.1016 to 1.0155 | −0.0964 to 0.9957 | 1/7 → 0/7 |
| Strongest | 0.2755 | −0.0659 to 0.6584 | −0.0644 to 0.6436 | 1/7 → 0/7 |

The original procedure reproduces both reported intervals to two decimals. A lower endpoint of +0.00032 for a single week grouping in the first row should carry little weight. Even the position of the upper endpoint relative to one changes with resampling. The longer check provides no new data. I retain the original result.

There were 175 different nonempty sets of observed dates within seven consecutive calendar days. I dropped each set once, retaining the buoy calibration. The mean-current slope ranged from 0.283 to 0.548 and the strongest-level slope from 0.185 to 0.359. Both minima occurred when omitting June 21–23, 2023, both maxima when omitting April 26–May 2, 2022. The dates shown are the observed endpoints. April 24–27, 2022 carried the most weight by the regression denominator, 15.7% and 15.9%. The two recorders separately gave 0.369 and 0.521 for the mean, 0.242 and 0.331 for the strongest level.

**Limit.** This checks the single-track slope. It does not repeat the water-only simulation for 252 pairs, identify active swimming, or establish coordinated behavior.

## Replay

Use Python 3.12, NumPy 2.3.5 and Git in a checkout of this revision. A fresh code archive reproduced the full transcript. The program reads pinned input blobs through Git and imports no parent analysis. Sources are the [archived track and compass inputs](https://github.com/abarsegov/whales2human/tree/397a24d8cd7f16e44af40657a3740560f96cbc91/experiments/gulf-water) derived from SADEON, [range and M01 files supplied by @lemonleks](https://github.com/abarsegov/whales2human/tree/397a24d8cd7f16e44af40657a3740560f96cbc91/experiments/gulf-water/measured) and the buoy model. See the [source register](https://github.com/abarsegov/whales2human/blob/397a24d8cd7f16e44af40657a3740560f96cbc91/SOURCES.md) for credits. The projection uses the geometric construction in our [previous compass audit](https://github.com/abarsegov/whales2human/blob/851798b6a1f1406c3a278ad7f7cbc3e0428ee68e/experiments/tide-compass.md).

```sh
set -eu
git fetch https://github.com/DenisSergeevitch/whales2human.git refs/pull/3410/head
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
P=$(mktemp -d)
python -IB experiments/buoy_slope.py all . > "$P/check.txt"
diff -u experiments/buoy-slope.txt "$P/check.txt"
```
