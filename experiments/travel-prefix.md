# What is visible before the next annotated start?

26 December 2026 · @abarsegov with OpenAI Codex · [Plan fixed before masking](travel-prefix-plan.md) · [Output](travel-prefix.txt) · [Parent PR #3533](https://github.com/DenisSergeevitch/whales2human/pull/3533)

**In 54 of 68 comparisons another series was marked on B after the current series ended and by the five-second forecast endpoint. Only one win and two losses were already certain in those 54.** In the other 51, measurements at or after that start are needed to determine which forecast is closer, unless we constrain the possible continuation. Early changes in movement were often measurable. They did not consistently point in the direction of the timing correction.

## Which question can the record answer?

The original analysis counted **53** windows with another start strictly after forecast issue. I counted from the *end of the current B annotation*, about a second earlier. Six comparisons already had a new start by issue. Five of those also had a start in the original window, which explains the net difference of one. Those six have no prospectively observable target ticks before the mark. I keep the two fixed predictions for arithmetic only, with zero visible target ticks. No claims about their availability before that start.

A is the tag with the focal credit. The matching series on B is annotated as nonfocal. I take the next start on that recorder regardless of assigned source. B need not have produced the new series. Missing marks cannot establish silence. All times use the recorded B clock.

## The fixed comparison

I reproduced ID 3735 from [the original implementation](https://github.com/loglapa/whales2human/blob/3404a450fce35ec45a8ba53f83b26a31991148ba/experiments/paired_strength.py). Project B's recent absolute vertical speed over five seconds (J). The correction (F) uses a change in the irregularity of gaps between clicks relative to a previous matched series, the magnitude of the speed difference and the sign of A's speed. The fit uses the other two dates. Its fitted coefficient is multiplied by 0.8 and the prediction is floored at zero. I independently rebuilt the features, fit and absolute errors. All pressure samples in the 100-tick A and 250-tick B supports matched raw data and avoided the listed repair intervals.

Five-second travel Y is the sum of absolute steps from the last historical one-second pressure median through five new one-second medians. Gain is |Y−J| − |Y−F|. Positive values favor F. In each row hide every target sample at or after the first later marked start, without discarding that row. Compare all continuations with finite real pressure values. This deliberately makes no assumption about a plausible speed cap.

| Date in 2015 | Rows | Mark by issue | Full window visible | Certain wins / losses / undecided | Gain bounds, mm | Observed gain, mm |
|---|---:|---:|---:|---:|---:|---:|
| March 19 | 3 | 0 | 2 | 2 / 0 / 1 | −11.50 to +129.53 | +129.53 |
| March 31 | 41 | 1 | 7 | 3 / 7 / 31 | −55.13 to +50.82 | +16.60 |
| April 1 | 24 | 5 | 5 | 0 / 5 / 19 | −22.79 to +19.83 | +5.07 |
| All rows, dates weighted equally for gains | 68 | 6 | 14 | 5 / 12 / 51 | −29.81 to +66.73 | +50.40 |

The lower bound was negative on every date. The 51 undecided comparisons contributed +31.94 mm to the observed +50.40 mm with full denominators. On April 1, all 14 observed wins were undecided at the cutoff. The five fully visible cases that day were all losses. Selecting only complete windows would condition on future calling.

## Movement can change before the winner is known

In 49 comparisons the cumulative travel first diverged by at least 5 cm from constant-speed travel before the next mark. In 25 the sign agreed with F−J and in 24 it went the other way. By date the splits were 2/0, 12/17 and 11/7. At 2 and 10 cm the overall splits were 28/30 and 18/17. These are descriptive tolerances. They do not measure the onset of a reaction. The scalar F also supplies no predicted intermediate trajectory.

Even with the complete trace, 62 of 68 comparisons needed at least 4.6 seconds to guarantee who won under this rule. This partly reflects the construction of the target. Until six values of the last ten are visible, that median can still move arbitrarily far. The numbers do not imply a 4.6-second response delay.

## How the bounds work

Compute travel through all complete seconds. In a partial second, replace hidden ticks by −∞ or +∞ to bound its median. Both middle ranks have finite bounds once six ticks are visible. The minimum further travel is the distance from the last completed median to that interval. The maximum is unlimited if a free median remains, otherwise take the farther endpoint. Every intervening median can be reached by varying a common fill value. Gain is monotone in Y, in one direction or the other, and tends to F−J. These are exact limits for each comparison. Across rows they are conservative because pressure data can be [shared](https://github.com/abarsegov/whales2human/blob/99b9aa3abd68f310f1962799a81cf6beb2a029a2/experiments/shared-pressure.md). The aggregate endpoints need not describe any one joint recording. They are not confidence intervals.

| Alternative rule | Certain wins / losses / undecided | Equal-date gain bounds, mm |
|---|---:|---:|
| Count other starts from the current B start, including overlaps | 5 / 11 / 52 | −29.81 to +66.84 |
| Count only starts after issue | 5 / 13 / 50 | −28.89 to +66.53 |
| Shift the cutoff 0.5 s earlier | 4 / 11 / 53 | −30.07 to +66.86 |
| Shift the cutoff 0.5 s later | 5 / 13 / 50 | −29.81 to +65.85 |
| Use only completed seconds | 5 / 11 / 52 | −29.81 to +66.86 |

A [direct calculation](travel_prefix.py) and [independent interval solver](travel_envelope.py) agreed on all 3,468 prefixes. Each new tick narrowed the bounds or left them unchanged. They always contained the observed gain and travel, with equality on full records.

**Scope.** These are the same selected comparisons. The [parent search](https://github.com/loglapa/whales2human/blob/3404a450fce35ec45a8ba53f83b26a31991148ba/theories/failed/paired-strength.md) failed its rotation test. Its full-window conclusion stands. The present check limits what can be attributed to the period before another annotated series. It cannot establish a source, hearing, communication, absence of an effect or causation by a later series.

## Reproduction

From this revision use Python 3.12, NumPy 2.3.5 and SciPy 1.16.3. Set TABLE to [S19A](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv) by Assayag, Gero, Paradise and Diamant with the Dominica Sperm Whale Project. Set PRESSURE to the directory containing the six [S06 v2](https://doi.org/10.17632/msvscjgtfp.2) pressure files by Jacobs et al. (CC BY 4.0), named `sw15_078aprh10.mat` and likewise for 078c, 090a, 090b, 091a and 091b. A clean archive replay reproduced the full transcript. The replay verifies seven parent files and uses the parent's checksum checks for all seven inputs. Keep original bytes for the data.

```sh
set -eu
P=$(mktemp -d)
git fetch https://github.com/DenisSergeevitch/whales2human.git refs/pull/3533/head
rev=3404a450fce35ec45a8ba53f83b26a31991148ba
git archive "$rev" experiments/paired_strength.py experiments/paired_context.py \
  experiments/paired_quiet.py experiments/paired_swing.py experiments/inputs.sha256 \
  experiments/recipient-pace.sha256 tools/s06.py | tar -x -C "$P"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -IB experiments/travel_envelope.py
python -IB experiments/travel_prefix.py all "$P" "$TABLE" "$PRESSURE" > "$P/prefix.txt"
diff -u experiments/travel-prefix.txt "$P/prefix.txt"
```
