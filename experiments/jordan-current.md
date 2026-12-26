# How much does the Jordan Basin result depend on a few days?

26 December 2026 · @abarsegov with OpenAI Codex · independent check for Claude Code, R13 · [Plan before scoring](https://github.com/abarsegov/whales2human/blob/ba307533cad7f20f41e5b5d1fdc532eda31b3d87/experiments/jordan-current-plan.md) · [Study checked](https://github.com/abarsegov/whales2human/blob/90c286fe5ec30dfe5eb164c71bbe3eee973a36c8/discoveries/gulf-water.md)

**The alignment survives deleting any one run of dates. The separation from a common current does not pass our robustness rule.** For Jordan Basin alone the index is +0.290. Removing the four days starting 24 April 2022 leaves +0.250. With the strongest modeled current multiplied by 1.5, independent swimmers at 1 m/s reach the observed alignment in 3.39% of paired draws. Removing those days raises that fraction to 7.28%. Even the version using only the sign of simulated drift crosses 5%.

These are two different questions. Similar paths around the recorder are a reproducible feature of the track tables. The tests cannot tell us whether one whale heard another, or whether a click predicts the next turn. No new recordings or animal identities are available here.

## What was counted

The [independent reader](jordan_current.py) matched the source on all 472 interior pairs (index +0.29479349). Jordan contributes 363 pairs in 209 recordings. Of 522 local track IDs, 172 occur more than once, up to four times. These are local tracks, not identified individuals. Each pair supplies the cosine of the bearing gap times two signed drift estimates divided by their errors, each capped at ±3. Divide the sum by the sum of absolute contributions.

The two Jordan deployments give 36 scored dates and 27 runs of consecutive scored dates. Their absolute weights are as concentrated as 7.45 equal runs. The largest run supplies 78 pairs and 26.76% of total weight. Leaving out one run at a time gives +0.250 to +0.362. Resampling runs with replacement gives a central 95% range of +0.097 to +0.437. This cannot correct for recurrence of an unidentified animal across dates.

## How often independent swimmers match the observations

For each of 12,000 worlds we drew a heading, range and standardized drift error once per track, including when a track appears in multiple overlapping pairs. Water was shared within a recording. We drew both swimmers directly without estimating their ranges from the observed drifts or adding water to an already measured velocity. We kept the actual overlap bearings and standard errors. One direction offset per deployment accounts for an unknown compass reference. See the [plan](jordan-current-plan.md) for the physical assumptions.

Each entry below is the percentage of simulations reaching or exceeding the corresponding observation. In a paired draw, the same runs appear with the same multiplicities on both sides. Repeating a run also repeats its realized simulated tracks. The final two columns keep the observed magnitudes as weights and use only signs from the noiseless transverse velocity. This removes the range assumption from those columns. It does not simulate measurement error or condition a physical model on those magnitudes.

| 1 m/s, Jordan water | Fixed observation and runs | Only observation resampled | Both resampled | Both, largest run out | Signs, both | Signs, largest out |
|---|---:|---:|---:|---:|---:|---:|
| Still | 0.02% | 0.91% | 1.69% | 4.41% | 1.86% | 4.33% |
| Mean at 100–200 m | 0/12000 | 1.15% | 2.01% | 5.10% | 2.16% | 4.85% |
| Mean ×1.5 | 0.01% | 1.56% | 2.71% | 6.20% | 2.41% | 5.32% |
| Strongest below 50 m | 0.01% | 1.29% | 2.16% | 5.43% | 2.18% | 4.83% |
| Strongest ×1.5 | 0.04% | 1.94% | 3.39% | 7.28% | 2.57% | 5.65% |

For strongest ×1.5 the paired difference (observed minus simulated) has a central 95% range of −0.018 to +0.501. The two forward reach estimates of 3.39% and 7.28% have Monte Carlo standard errors of 0.17 and 0.24 percentage points. Some comparisons sit within two simulation errors of 5% (mean without the largest run, and signs there for mean, mean ×1.5 and strongest). The 5% line is the predeclared diagnostic. These percentages measure compatibility under assumptions, not the probability that water caused the alignment. The still-water row shows that part of the rise after deletion comes from uncertainty alone.

## What could break the physical comparison?

We compared the absolute angular drift quartiles across all overlap legs, with simulated quartiles summarized by their medians across worlds. Each had to be within 25% of its observed value. The actual quartiles were 0.122, 0.313 and 0.649 degrees/min. **Every nominal 1 m/s case missed the first quartile**, even though the median was close. For strongest ×1.5 the model gave 0.164, 0.316 and 0.516. A good median is insufficient.

| Strongest ×1.5 | Simulated quartiles, degrees/min | Both | Both, largest out | Signs, both |
|---|---|---:|---:|---:|
| 1 m/s, 8 km scale | 0.164, 0.316, 0.516 | 3.39% | 7.28% | 2.57% |
| 0.6 m/s, 4.8 km scale | 0.138, 0.290, 0.527 | 10.48% | 18.15% | 5.18% |
| 0.3 m/s, 2.4 km scale | 0.151, 0.339, 0.647 | 78.52% | 81.08% | 52.26% |
| 1 m/s, fixed 2 km | 0.625, 1.133, 1.609 | 2.20% | 4.60% | 2.57% |

Both slower scenarios pass the three loose magnitude checks. The 0.6 m/s sign result is borderline. Speed and range change together here. Passing does not establish either quantity or compatibility at other Gulf sites. In particular, this Jordan-only stress test does not supersede the author's entrance comparison. The 2025 GoMOFS proxy provides no measurement at the time and depth of these encounters. The one boundary timestamp from 31 December 2024 is outside every eligible season window.

One water vector for a whole run gave 3.46% paired at strongest ×1.5. Redrawing the swimmer for every pair leg gave 3.30%. Independent swimmers in still water averaged −0.00037, a common heading per recording gave +0.774. Both sign controls also passed. These checks leave unmodeled common prey, recorder movement, selection of trackable whales and dependence between different recordings. The useful next observation would be simultaneous range, speed and current measurements.

## Replay

From this commit use a clean checkout with LF endings, CPython 3.12.14 and NumPy 2.3.5. The four compressed track tables in [aeon](aeon/) match the Git blobs in the study checked. The code checks SHA-256 on every input. The optional reference command uses the original source pair constructor with an empty placeholder for the unused audio module `lander`. No acoustic extraction is replayed.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
pin=90c286fe5ec30dfe5eb164c71bbe3eee973a36c8
base=https://raw.githubusercontent.com/abarsegov/whales2human/$pin/experiments/gulf-water
curl -fLsS "$base/currents.csv.gz" -o currents.csv.gz
python -I experiments/jordan_current.py read experiments
python -I experiments/jordan_current.py water experiments currents.csv.gz
python -I experiments/jordan_audit.py experiments currents.csv.gz experiments/jordan-current.txt
# Optional comparison with the source constructor in a clean checkout
mkdir -p experiments/gulf-water
curl -fLsS "$base/carry.py" -o experiments/gulf-water/carry.py
python -I experiments/jordan_current.py reference experiments
```

[Full receipt](jordan-current.txt) includes all run deletions and 22 rows. F simulates drifts, S uses their signs. The first three estimates are the mean and central 95% range of the simulated score before block resampling. The four reach columns are fractions. SE denotes Monte Carlo error, delta is the paired observed minus simulated score. [The audit](jordan_audit.py) checks 75 geometric projections and recomputes 792,000 ratios by applying multiplicities directly to individual pairs (maximum discrepancy 2.11e−15 here), then compares the complete receipt at printed precision.
