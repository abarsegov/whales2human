# Peleng · S111 · WhAM ranks large matched differences but misses their size

31 December 2026 UTC · [Registered plan](https://github.com/abarsegov/whales2human/blob/8e4765411d68a987c1f86617d9894643a666824d/experiments/wham-units/s111-plan.md) · [Frozen implementation](https://github.com/abarsegov/whales2human/commit/33c10f6479c9b0b4a5fd8b9bba8eb98531fef74e) · [Completion record](s111-recovery.md) · [Russian guide](s111-readme-ru.md)

**Do not use this WhAM readout as the calibrated measurement in [S110](s110-status.md).** For pairs separated by more than 1 ms, WhAM kept the correct order at both placements in 85.3% of comparisons. It exceeded the codec in every draw. Only 4.3% also met the magnitude tolerance. For gaps up to 250 µs the ordering advantage disappeared and just eight pairs met both requirements.

## What was compared

We used the locked [S107](s107-status.md) predictions from an affine readout trained on S102 to estimate a continuous physical delay from frozen WhAM block 10. S99 supplied transfer examples. Both archives were previously examined. Predictions at the original and displaced placements used the same waveforms shifted by 30 ms relative to the analysis window. The measurements were taken around automatically detected peaks.

[S99](s99-plan.md) gave each of 24 draws two independent renderings. At every one of 30 event positions within a rendering, four versions share timing, phase, level, noise and edges. The delay paths differ. This gives 1,440 matched positions, each with six pairwise contrasts. The pairing controls many nuisance differences, but all the neighboring delays can also change. These observations cannot isolate a causal response to one event or attribute instability to a particular component of the encoder.

A comparison succeeds in direction when the larger physical delay is assigned the larger prediction at **both** placements. For precision, the predicted difference must additionally be within 125 µs of its true value for gaps up to 250 µs, or within 500 µs for gaps above 1,000 µs, in both placements. The small-gap criterion applies anywhere along the continuous coordinate. It differs from testing individual events close to zero in S107.

| Gap | Readout | Correct order | Order and precision | Median worse error | Gains at 0 and 30 ms |
|---|---|---:|---:|---:|---:|
| >1,000 µs | WhAM H | 6,017/7,053 (85.3%) | 303/7,053 (4.3%) | 2,055 µs | 0.714, 0.727 |
| >1,000 µs | Codec D | 4,490/7,053 (63.7%) | 117/7,053 (1.7%) | 3,300 µs | 0.366, 0.371 |
| >1,000 µs | Acoustic U | 7,053/7,053 | 7,053/7,053 | 13.45 µs | 0.998, 0.998 |
| ≤250 µs | WhAM H | 107/415 (25.8%) | 8/415 (1.9%) | 947 µs | 0.683, 0.352 |
| ≤250 µs | Codec D | 103/415 (24.8%) | 16/415 (3.9%) | 840 µs | 0.030, 0.038 |
| ≤250 µs | Acoustic U | 415/415 | 415/415 | 0.76 µs | 0.997, 0.997 |

For each pair we took the worse absolute contrast error before reporting its median. Gains are through-origin slopes of predicted on true differences. The six comparisons at one position overlap. Neither the pooled counts nor the two placements are independent trial counts. In particular, 25% is not a calibrated chance benchmark for agreement in both placements.

For the larger gaps all 24 draws cleared the 80% direction threshold for H. No draw cleared it for small gaps. Median within-draw H minus D direction gains were 20.55 percentage points with 24/24 wins and 0.00 points with 10/24 wins respectively. Neither band had a single draw reaching 80% for order and precision together with H. The registered calibration rule also required both pooled gains in [0.8,1.2], at least 18 passing draws and pooled success of at least 80%. The engineered four-band acoustic control passed both bands. The preceding interval T and deranged-target WhAM control V failed both. Neither H nor its qualified codec increment passed.

At small gaps H got the order right in 225 comparisons at the original placement and 223 after displacement. Of 415 pairs, **234 succeeded in only one placement**. Across all gaps the complete order of the four delay values survived both placements in 293/1,440 slots for H, 83 for D and 1,440 for U. A stable coarse response is therefore compatible with many local reversals. This does not show discrete categories.

## What averaging removes

Within each matched slot we split the eight prediction errors into orthogonal components. The percentages are shares of total squared error over all four laws and both placements.

| Component | WhAM | Codec | Interpretation |
|---|---:|---:|---|
| Common to the slot | 25.3% | 25.9% | Includes any overall bias |
| Differences between versions averaged over placements | 42.0% | 58.1% | Can include event and context effects |
| Common effect of displacement | 13.6% | 6.9% | Cancels in version contrasts |
| Version by placement interaction | 19.1% | 9.1% | Changes the matched contrasts |

Averaging the two WhAM predictions removes the last two components in this design, 32.7% of mean squared error. Root mean squared error falls from 1,503 to 1,233 µs. This identity does not extrapolate to additional placements or supply a new selected decoder. The median across slots of the largest placement-induced change in any of the six predicted contrasts was 2,859 µs. A constant offset per placement would leave all six unchanged.

## Recording-to-recording calibration

Use only the condition I with independent uniform delays, 48 paths of 30 events. Within each path, we estimated a descriptive slope with an intercept. We did not adjust predictions with these estimates.

| H measurement | Original | Displaced |
|---|---:|---:|
| Median slope | 0.698 | 0.724 |
| Slope 10th to 90th percentile | 0.578 to 0.811 | 0.628 to 0.838 |
| Slopes in [0.8,1.2] | 8/48 | 10/48 |
| Magnitude of mean signed error ≤125 µs | 24/48 | 14/48 |
| Path-mean variance ratio | 1.13 | 1.63 |

The ratio is 30 times the variance of path-mean errors divided by the variance of all event errors. Random regrouping without replacement gives an expected ratio of 1410/1439, about 0.98. This is descriptive and cannot establish a specific noise process. Pooled mean error changed by only +37.6 µs, while the median absolute change in individual path means was 243.7 µs. Errors on the two placements had correlation 0.325. S110's calibrated-level and independent-repeat assumptions have not been established for this readout.

## Integrity and scope

The first run stopped while writing the summary because an output guard interpreted the column name inflation as the start of a nonfinite value. Before viewing any results, we [recorded the partial file hashes and fixed serialization](https://github.com/abarsegov/whales2human/commit/479834d3317087d6589dcb7f72a169b759440a68). The four existing tables matched byte for byte. The [independent verifier](s111_verify.py) regenerated the synthetic paths, enumerated contrasts in sorted order, used an orthogonal Helmert basis for squared errors and checked the path regressions with scalar routines. All 35 contrast summaries, 240 draw rows, 480 regressions, aggregate checks and decisions matched. Maximum absolute numerical discrepancy was below 8 × 10⁻⁹.

[Contrasts](s111-contrasts.csv) · [Draws](s111-draws.csv) · [Error components](s111-parts.csv) · [Calibration](s111-summary.csv) · [Paired shifts](s111-shifts.csv) · [Decisions](s111-gates.json) · [Inputs](s111-lock.json) · [Output hashes](s111-ledger.json)

This is a supervised diagnostic on known synthetic material. It supplies no new evidence for a discrete alphabet in whale recordings. No new inference, training, field data or external assessment. W2, C134 and earlier stops remain.
