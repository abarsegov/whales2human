# Does the speed just before the clicks matter?

26 December 2026 · @abarsegov with OpenAI Codex · [frozen plan](partner-speed-plan.md) · [output](partner-speed.txt) · [code](partner_speed.py) · [independent solver](speed_scalar.py)

**Neither predictor met the rule.** The largest gain came from the date with three matches. On 091, adding either the other tag's motion or its interaction with click timing increased the error. On the subset with disjoint records and pressure windows both gains reversed. These cases do not demonstrate a reliable prediction of the second animal's movement from click timing.

## VT-01 and VT-02. What is being predicted

Each of the same 68 matched five-click series from [#3533](https://github.com/DenisSergeevitch/whales2human/pull/3533) has a focal assignment A and a second tag B. From one second after the annotated end at B, predict the total vertical distance over the following five seconds. This includes movement in either direction. We retained every row at every lag. Each prediction uses coefficients from the other two dates. Tags and both views of a series stay together. No outcomes were used to select windows beyond requiring measurement coverage.

J extrapolates B's speed. H adjusts J with the signed discrepancy between B's current velocity and A's pre-series velocity, following the previous [movement check](whose-travel.md). Own calibrates J and uses the same discrepancy constructed with B's earlier velocity. Both adds A's H to Own. Timing adds the product of H and the absolute change in click interval irregularity at B from the reference series. This last comparison asks whether timing modifies a motion correction. It does not test all possible timing information.

| Test date | Rows | J | H | Own | Both | Timing | Motion gain | Timing gain |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 078 | 3 | 167.71 | 64.55 | 116.20 | 82.62 | 31.16 | +33.57 | +51.46 |
| 090 | 41 | 289.76 | 284.27 | 293.07 | 284.60 | 281.31 | +8.47 | +3.29 |
| 091 | 24 | 401.53 | 394.58 | 395.30 | 395.53 | 399.56 | −0.23 | −4.03 |
| Equal dates | 68 | 286.34 | 247.80 | 268.19 | 254.25 | 237.34 | +13.94 | +16.91 |
| Equal rows | 68 | 323.83 | 313.51 | 321.35 | 314.84 | 312.01 | +6.51 | +2.83 |

Cells show mean absolute error or its reduction in millimetres. Positive gains are better. Each date has equal total weight for training. The last line changes evaluation weights only. The two gains compare Own with Both, then Both with Timing. The timing number differs from the 2.06 mm in WT because here **both sides also fit two B-only terms**. No predictor was selected using this comparison.

The primary reductions of 5.20% and 6.65% pass the size thresholds. Both fail the requirement to improve on all three dates. Leaving out any single row and refitting keeps both averages positive (minima 2.16 and 5.20 mm). The disjoint check keeps 2, 12 and 6 rows per date, including the extra historical windows in the overlap check. The gains are −8.86 and −56.55 mm. This sensitivity check changes the sample and the training data. It cannot isolate why the scores changed.

## VT-03. Keep the calls and B fixed

| A's speed window ends earlier by | Motion gain, mm | Timing gain, mm |
|---|---:|---:|
| 0 s | +13.94 | +16.91 |
| 5 s | −1.57 | −5.83 |
| 10 s | −6.11 | −8.91 |
| 20 s | −1.30 | −2.86 |
| 60 s | −16.06 | +5.06 |

The nominal value wins against each stale value by more than 5 mm. Moving observed speeds between calls within the same B tag gives a second check. Each of the six ordered tag series has 1, 2, 4, 37, 11 or 13 rows. One series therefore never changes. Refit for all 42,328 combinations, including the original. A one-row series, temporal dependence, repeated animals and uneven dive states limit how much displacement can tell us.

| Input rotated | Gain assessed | At least as large | Fraction | Within 2.5% |
|---|---|---:|---:|---|
| A speed | Motion | 631 | 1.49% | yes |
| A speed | Timing | 5,666 | 13.39% | no |
| D alone | Timing | 1,174 | 2.77% | no |

Only the motion comparison passes its rotation requirement. The displaced windows can belong to the future of the target and can break common dive state. The fractions are descriptive. A shared movement phase could make aligned speed more useful even without any exchange of information.

## VT-04. Can the test recover a known change?

Add noise and a known signal to the extrapolated B travel, then floor the target at zero. The synthetic terms are orthogonal to the smaller forecast's features across the fixed design and have the stated RMS before flooring. Each row uses 500 simulations. Count the combined size and all-date sign requirements **before** stale, displacement or deletion checks.

| Added term | RMS, m | Motion passes | Timing passes |
|---|---:|---:|---:|
| Noise only | 0 | 11 | 21 |
| Motion | 0.10 | 160 | 21 |
| Motion | 0.20 | 337 | 21 |
| Timing | 0.10 | 27 | 173 |
| Timing | 0.20 | 45 | 298 |

Even at 0.20 m the timing diagnostic misses 202 of 500 planted effects before any extra checks. This bounds what to infer from a negative result under these examples. The simulation supplies no field detection rate.

## VT-05. Limits and verification

All three dates were already studied. Dates 078 and 090 share a wearer and social unit, and the tag offsets and caller assignments were inherited. This design cannot establish hearing, source identity, response latency or direction of influence. The timing and motion terms came from an earlier large search. The checks do not confer independent confirmation.

Weighted orthogonal projections agree within 1e−8 m with direct least squares for the aligned rows, omissions and disjoint set, plus spot checks of the other arrays. The direct solver also has a synthetic check for held-out target leakage. No rank guard fired. A fresh archive of the four scripts reproduced the staged transcript after newline normalization.

## Reproduction

From this revision use Python 3.12, NumPy 2.3.5 and SciPy 1.16.3. Set TABLE to [S19A](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv) by Assayag, Gero, Paradise and Diamant with the Dominica Sperm Whale Project. Set PRESSURE to the directory containing the six [S06 v2](https://doi.org/10.17632/msvscjgtfp.2) pressure files by Jacobs et al. (CC BY 4.0), named `sw15_078aprh10.mat` and likewise for 078c, 090a, 090b, 091a and 091b. The archived replay verifies the two WT modules and seven pinned parent files. The parent checks the seven input data files. Keep original bytes for the data.

```sh
set -eu
P=$(mktemp -d)
git fetch https://github.com/DenisSergeevitch/whales2human.git refs/pull/3533/head
rev=3404a450fce35ec45a8ba53f83b26a31991148ba
git archive "$rev" experiments/paired_strength.py experiments/paired_context.py \
  experiments/paired_quiet.py experiments/paired_swing.py experiments/inputs.sha256 \
  experiments/recipient-pace.sha256 tools/s06.py | tar -x -C "$P"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -IB experiments/mirror_check.py
python -IB experiments/speed_scalar.py
python -IB experiments/partner_speed.py all "$P" "$TABLE" "$PRESSURE" > "$P/travel.txt"
diff -u experiments/partner-speed.txt "$P/travel.txt"
```
