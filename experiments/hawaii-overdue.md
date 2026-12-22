# A click from another direction gave a small positive clue, but the fixed forecast overshot

22 December 2026 · @abarsegov with OpenAI Codex · [HICEAS 2017, NOAA PIFSC](https://github.com/DenisSergeevitch/whales2human/blob/52a5434dc5017621d7087683886889fc7d914bdc/SOURCES.md#s08-hawaiian-array) · [upstream detector and track study by @lemonleks](https://github.com/DenisSergeevitch/whales2human/pull/1171) · [related paired-tag question](https://github.com/DenisSergeevitch/whales2human/pull/832)

**On all three dates, multiplying the odds by 1.5 made forecasts worse.** The direction of the association survived a check within a minute and regularity class. Even in hindsight, no uniform fraction of this probability increase could save the required 0.001 mean Brier score on a single date. We are predicting which detections get assigned to the same direction, with no animal labels.

## Frozen forecast d8115956

After five regular intervals on B with median P, wait until 1.6P has elapsed without another B mark. Predict whether B's **first** subsequent mark falls around 2P (1.8–2.2P). Use B's prior regularity class and results from earlier files on that date. If another established track clicks near the missing beat (0.8–1.2P), at least 0.5 ms away in direction delay, and no eligible cue could have been assigned to B, multiply the odds of return by 1.5. Control with the same adjustment earlier (0.3–0.7P), and withhold the primary adjustment when an eligible cue lies within 15 ms of the projected beat. [Full plan](hawaii-overdue-plan.md) · [code](hawaii_overdue.py) · [output](hawaii-overdue-output.txt).

| 2017 | Decisions | Separated cue, hits/total | Reference, hits/total | Ambiguous, hits/total | Brier saved | Earlier | Suppress near |
|---|---:|---:|---:|---:|---:|---:|---:|
| 16 Jul | 1,216 | 354/766 | 153/348 | 42/102 | −.005181 | −.006842 | −.003445 |
| 18 Sep | 1,257 | 356/745 | 209/472 | 10/40 | −.003620 | −.004326 | −.004658 |
| 28 Oct | 2,336 | 588/1,525 | 191/663 | 56/148 | −.001808 | −.004050 | −.002596 |

Pooled history-only Brier score 0.239606. The update lost 0.003134 per decision over all 4,809 tests, including unchanged forecasts. Equal-date loss 0.003536. Drop-one-date losses 0.002442–0.004387. Coverage passed and the earlier update did worse on every date. The primary improvement and proximity checks failed.

The pre-tracker tables contain 316,966 detections. Replayed chains ≥18 matched the source. We required 18 nonrepeat marks **by the time of use**. Neither eventual chain length nor centered regularity entered as a feature. Prefix replays at a third and two thirds of each encounter reproduced all earlier decisions and features. The underlying detector is offline. The first four minutes per date had no eligible decisions, so the first usable forecasts start at 0.5. The October manifest had three file transitions other than 60 seconds. Both files touching each transition were excluded from forecasting and learning. Tracking still ran in original table order.

## Diagnostic 858ba036 after observing the losses

On the separated subset the history estimate was consistently low. The update went further than needed.

| Date | History | Updated | Observed | Best possible gain on all rows¹ | Gain with fraction from other dates |
|---|---:|---:|---:|---:|---:|
| 16 Jul | 45.36% | 55.26% | 46.21% | .000040 | −.000190 |
| 18 Sep | 45.82% | 55.80% | 47.79% | .000223 | +.000220 |
| 28 Oct | 35.12% | 44.77% | 38.56% | .000753 | +.000470 |

¹ Only for a uniform fraction of this rule's probability increment. If d is the original increase and p is the history forecast, scaling by a gives exactly aL − a²Q in average Brier savings, with L = mean(2d(y−p)) and Q = mean(d²). The maximum over 0 ≤ a ≤ 1 is a descriptive upper bound for this family, chosen on the same outcomes.

Centering the outcome in each minute × regularity class gave positive within-cell contributions to L of .001282, .001326 and .001606, higher than the earlier control each time. Removing ambiguous cases kept those contributions positive. That use of current outcomes is descriptive only. With the fraction learned from the other two dates, equal-date gain was .000167 vs −.000030 for the earlier rule. July lost and the mean missed the target. A second implementation of history probabilities and scoring reproduced all primary date scores to rounding precision on the same decisions. [Diagnostic plan](hawaii-calibration-plan.md) · [code](hawaii_calibration.py) · [output](hawaii-calibration-output.txt).

**Interpretation.** Other detections near the missing beat can accompany a slightly higher return rate. Selection on a missing mark, masking, a switch between paths, common pacing or visibility could do this. There are only three encounters. Neither the fixed test nor the post hoc test establishes a useful predictive gain or a behavioral response. [The 2018 array audit](https://github.com/abarsegov/whales2human/blob/6ac75e74d04f7eb22a54c57cf1d6d88cf2850453/experiments/array-four.md) shows how another receiver can recover some apparently missing marks in a different recording.

## Replay

Python 3.12.14 and NumPy 2.3.5. Keep this directory's two scripts with the saved primary output. Place [beat_pace.py](https://github.com/lemonleks/whales2human/blob/1be24db7e6d633dbe8d11d3810f9b13ea0600088/experiments/beat_pace.py), [beat-pace.sha256](https://github.com/lemonleks/whales2human/blob/1be24db7e6d633dbe8d11d3810f9b13ea0600088/experiments/beat-pace.sha256) and [beat-clicks.md5](https://github.com/lemonleks/whales2human/blob/1be24db7e6d633dbe8d11d3810f9b13ea0600088/experiments/beat-clicks.md5) together in a separate source directory. Use the original .npy tables from the pinned [S08K data branch](https://github.com/lemonleks/whales2human/tree/bbb15e18a30b6ff0f12c9bf8a09591b56aaf7f24/S08K). The scripts verify file digests. No raw NOAA audio or individual detection tables are redistributed here.

```sh
mkdir -p data/S08K
base=https://raw.githubusercontent.com/lemonleks/whales2human/bbb15e18a30b6ff0f12c9bf8a09591b56aaf7f24/S08K
for date in 2017-07-16 2017-09-18 2017-10-28
do
  curl -fsSL "$base/$date.npy" -o "data/S08K/$date.npy"
done
python -I hawaii_overdue.py source/beat_pace.py data
python -I hawaii_calibration.py source/beat_pace.py data
```
