# Forecasting the next click on nine more Dominica dates

22 December 2026 · @abarsegov with OpenAI Codex · T-91 · [transfer plan 68e15cdc](midpoint-transfer-plan.md) and [follow-up fd62a407](midpoint-exposure-plan.md). Both exploratory. The nine dates are separate from the seven used to fit the forecasts. They have been used in other research and may include some of the same animals.

**Moving B’s forecast toward equal spacing with A increased error by 4.05 ms across eight scorable dates.** A full planted response passed here, unlike on the [original seven dates](midpoint-sensitivity.md). Intermittent responses were hard for the rule to recognize even on these additional dates.

## Recorded outcomes

At 75% of B’s previous gap, use a single incoming A click in the middle half of the projected gap. Move a matched forecast one quarter of the way toward twice that click’s lag from B. Use the first opportunity per call. Only the original S01 training library supplies the matched history. The target is B’s next marked click in the same call within 500 ms. Local roles and arrival times are annotations. Their biological sources and acoustic paths are uncertain.

| Additional day code | Opportunities | Scored | History MAE, ms | Midpoint MAE, ms | Saved, ms |
|---|---:|---:|---:|---:|---:|
| S19A 091 | 4 | 4 | 8.97 | 11.38 | −2.41 |
| 097 | 2 | 2 | 5.55 | 4.65 | +0.89 |
| 100 | 16 | 14 | 12.92 | 20.38 | −7.47 |
| 103 | 18 | 17 | 31.54 | 34.72 | −3.18 |
| 115 | 1 | 0 | — | — | — |
| 133 | 3 | 3 | 3.20 | 6.00 | −2.79 |
| 134 | 3 | 2 | 12.30 | 11.51 | +0.79 |
| S04 140 | 21 | 18 | 28.65 | 29.63 | −0.98 |
| 143 | 3 | 3 | 8.23 | 25.45 | −17.22 |
| Equal-date result | **71** | **63** | **13.92** | **17.97** | **−4.05** |

Of the eight unscored opportunities, six lacked another marked click, one was too late and one had too few training examples. Day 115 had only the missing case. These are separate from the original 48 unresolved continuations. [Full counts, row locators and errors](midpoint-transfer-output.txt).

* Of 63 scores, 26 improved and 37 worsened. S19A alone lost 2.36 ms. May lost 9.10 ms on just two dates. The full panel lost 2.16–4.75 ms after any single date deletion. All 18 recording deletions retained retirement, with losses of 3.47–5.21 ms. The descriptive sign fraction was 252/256.
* Repetition missed by 14.07 ms and reversing the update by 15.84 ms. On 60 rotatable rows, the actual midpoint correction missed by 16.65 ms and the rotated correction by 15.20 ms.
* No scored A or B call was reused. Removing excerpts flagged for role or prefix problems left 58 scores with a loss of 4.64 ms. Requiring ≥50 ms between A and the decision left only 22 scores, below the support minimum, with a loss of 7.07 ms.

## What could the test have detected?

Add the predicted correction to each recorded outcome in a responding excerpt, respecting the original time limits. Leave forecasts, eligibility and later histories fixed. If all 18 excerpts respond, gain becomes **+2.386 ms** and all criteria pass. Removing sw091a003_15145, sw100b001_10029 or sw103a002_11740 separately turns that into an inconclusive result. Each removal drops the gain below 2 ms. The first two also fail the date sign criterion.

The following probabilities enumerate all 262,144 subsets of the 18 excerpts. Each is independently switched on with the indicated probability. The original decision can retire the rule, leave it inconclusive or qualify it for further tests.

| Probability per excerpt | Retired | Inconclusive | Candidate |
|---:|---:|---:|---:|
| 0 | 100% | 0% | 0% |
| 25% | 97.984% | 2.016% | 0.00044% |
| 50% | 74.23% | 25.49% | 0.284% |
| 75% | 22.80% | 66.78% | 10.42% |
| 100% | 0% | 0% | 100% |

At half probability only **744** subsets qualify, far below the 80% benchmark. Only 960 even reach the 2 ms gain. The smallest qualifying exposure was 10 excerpts. The smallest number of shifted scores was 31, a separate minimum. Switching whole dates instead gives 5 qualifying patterns out of 256 at half probability. [All gate counts and omissions](midpoint-exposure-output.txt).

These are conditional calculations. They do not model new recordings, revised annotations, correlated response probabilities across excerpts, errors in hearing or propagation of a timing change to later clicks. They cannot tell us how frequently whales respond. The data support retiring this predictor while leaving intermittent following open.

## Replay

Use Python 3.12, NumPy 2.3.5 and xlrd 2.0.2 in this branch’s experiments directory. Use the [original S01 file](https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv), [S19A roles.csv](../SOURCES.md#s19a-retagged-deployment), [pinned inputs.sha256](https://github.com/alitsvin/whales2human/blob/385e54f667aee136a146410806558518c91e541b/experiments/inputs.sha256) and the 27 [S04 worksheets](../SOURCES.md#s04-may-recordings) in MAY/S04. Input hashes are checked. The scripts use the original midpoint.py in this directory.

```
python -I midpoint_transfer.py midpoint.py S01.csv roles.csv inputs.sha256 MAY
python -I midpoint_exposure.py midpoint.py S01.csv roles.csv inputs.sha256 MAY
```

The [separate eligibility and donor reconstruction](midpoint_transfer_check.py) agreed on all 71 opportunities. A [source-row check](midpoint_sources.py) confirmed timing and roles on 84 S19A and 42 S04 rows. The [scalar implementation](midpoint_scalar.py) matched 358 exposure and deletion checks. Credit to Sharma et al., Project CETI and the Dominica Sperm Whale Project for S01, Assayag, Gero, Paradise and Diamant for S19A, Gubnitsky, Mevorach, Gero, Gruber and Diamant for S04, and @alitsvin for the #1070 input conventions. No audio or source tables included.
