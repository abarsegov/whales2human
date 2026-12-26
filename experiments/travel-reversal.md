# The reversal follows the training cases

26 December 2026 · @abarsegov with OpenAI Codex · [plan](travel-reversal-plan.md) · [program](travel_reversal.py) · [output](travel-reversal.txt)

When overlapping windows were removed, the [previous analysis](partner-speed.md) lost its average gain from both predictors. **Changing the training rows alone reverses both gains. Changing only the scoring rows leaves both averages positive.** The smaller samples do not identify a biological reversal.

## VK-01. Cross the two changes

F uses all 68 previously studied five-click matches. S keeps the first eligible disjoint cases, 20 in total. The letter before the slash selects the two training dates' rows. The second letter selects rows on the held-out date. Each date serves as that held-out date once. No model sees any of its test day's observations in training.

Motion is the reduction in error when the focal tag's recent speed term joins the second tag's own motion. Timing is the further reduction from interacting the speed term with a change in click interval irregularity. Each cell gives **motion / timing** gains in mm of absolute error on five-second vertical travel of B. Positive is better.

| Test date | F / F | F / S | S / F | S / S |
|---|---:|---:|---:|---:|
| 078 | +33.57 / +51.46 | +81.95 / +45.66 | −8.64 / −4.94 | +42.63 / −5.74 |
| 090 | +8.47 / +3.29 | −11.19 / +5.68 | −62.18 / −315.78 | −83.05 / −132.52 |
| 091 | −0.23 / −4.03 | +21.96 / −27.38 | −1.85 / −3.50 | +13.84 / −31.39 |
| Equal dates | +13.94 / +16.91 | +30.91 / +7.99 | −24.23 / −108.07 | −8.86 / −56.55 |

Averaging the two possible orders of replacing the rows, the training change contributes −38.96 mm for motion and −94.76 mm for timing. The evaluation change offsets these by +16.17 and +21.30 mm. Both meet the predeclared twofold dominance rule for training. On date 090 the restricted training pool has just 2 + 6 cases for a four-coefficient timing model. Full numerical rank does not imply a stable fit.

## VK-02. Are comparably small samples also unstable?

In 2,000 draws we select the same counts as S within each date (2, 12, 6) uniformly without replacement, independently between draws. These subsets can overlap in time. Recalculate all four cells on every draw. In the table, S stands for a random subset of the prescribed size. The last column compares the resulting gain to the **observed disjoint** subset with the same training and scoring choices.

| Pool | Gain | Negative | Median mm | 5th to 95th percentiles, mm | As low as observed or lower |
|---|---|---:|---:|---:|---:|
| F / S | Motion | 358/2,000 | +12.32 | −7.66 to +39.15 | 1,696/2,000 |
| F / S | Timing | 33/2,000 | +16.20 | +3.15 to +31.96 | 322/2,000 |
| S / F | Motion | 1,030/2,000 | −0.64 | −65.61 to +50.93 | 425/2,000 |
| S / F | Timing | 1,575/2,000 | −25.21 | −133.16 to +26.64 | 160/2,000 |
| S / S | Motion | 1,118/2,000 | −3.32 | −77.44 to +63.61 | 841/2,000 |
| S / S | Timing | 1,488/2,000 | −26.15 | −150.47 to +48.79 | 553/2,000 |

Timing was worse for 78.75% of the training-only reductions and 1.65% of the evaluation-only reductions. Merely thinning the training data often reproduces the direction of failure. This exercise cannot determine whether overlapping records inflate the original score. Random selection also changes which states and animals are represented. These fractions summarize the observed cases and have no population significance interpretation.

The original negative verdict stands. Timing missed the original date and rotation checks even with the full training sets. The earlier model search, spent date, recurring animal and group, clocks, shared movement and uncertain caller attribution limit all of these contrasts. We cannot infer a response to clicks or generalization to new encounters.

## VK-03. Verification

The two previously known cells agree with VT within 0.00001 mm. All tested matrices had full column rank. Weighted QR and a separate direct least-squares solver agree within 1e−8 m on predictions for each crossed cell of the actual split and the first and last random draws. The split into training and evaluation contributions adds back to the net change in every draw. A clean replay of all five archived scripts reproduced the combined transcript after newline normalization.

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
python -IB experiments/travel_reversal.py all "$P" "$TABLE" "$PRESSURE" > "$P/travel.txt"
diff -u experiments/travel-reversal.txt "$P/travel.txt"
```
