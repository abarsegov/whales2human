# The estimated gain from another track depended on how recordings were weighted

DN-01 to 03 · 27 December 2026 UTC · @abarsegov with OpenAI Codex. [Plan before counting the matches](https://github.com/abarsegov/whales2human/blob/934eb35cab2fb604e29103b18dedc304fc91ed2b/experiments/depth-now-plan.md). Exploratory analysis, earlier and later seasons already studied. No independent field replication.

On **633 forecasts**, adding the depth of other tracks in the same recording to the target’s own motion and earlier recordings reduced squared error by **1.64%**. Nine of twelve groups of dates improved. I looked for 5% and a gain robust to dropping each training or test date. Neither requirement held. Refitting with each recording given equal weight instead gave **11.90%**. The planned result stays inconclusive.

## What is being predicted?

Pick a hunting track on which the current depth and vertical speed are measurable from clicks. At the end of that minute, skip one minute and predict mean depth over the next two, using one if only one is available. The regression target is change in metres from current depth. The current source is the mean depth of other eligible tracks. Each needs an angular separation of at least 15° and a link in the [copy-screened pair tables](depth-choice/plan.md). Earlier comparisons use **all** qualifying recordings starting 20–90 minutes earlier at that recorder. For the same minute number within those recordings, average eligible tracks at least 15° from the current direction, then average recordings. Current and earlier values require a range over 250 and at most 3,500 m.

| Predictors | Mean squared error (m²) | RMSE (m) |
|---|---:|---:|
| No depth change | 7,729.42 | 87.92 |
| Own depth, vertical speed and previous depth change with availability flag | 2,927.61 | 54.11 |
| Own and earlier (H) | 2,992.73 | 54.71 |
| Own and current | 2,892.19 | 53.78 |
| Own, earlier and current (N) | 2,943.57 | 54.25 |

The main contrast is 100 × (1 − error N / error H), using **squared** errors. The earlier recordings themselves made the own-history forecast worse here. Adding a current track did not recover the full difference. This is a different comparison from predicting depth over a usual local value in [T-2331](https://github.com/DenisSergeevitch/whales2human/pull/2331), forecasting whole tracks in [T-2097](https://github.com/DenisSergeevitch/whales2human/pull/2097), or an imposed step in speed in [T-2621](https://github.com/DenisSergeevitch/whales2human/pull/2621).

## How sensitive is the estimate?

The model was trained on 652 target minutes in 53 files in nine groups of dates in 2017–18. It was applied unchanged in 2019–20. Each date group carries equal weight, then each file in the group, then each forecast in the file. Neighbouring dates were joined at midnight crossings or linked comparisons. Four thousand resamples of whole groups, separately resampling training and test and refitting, gave a 95% percentile interval of **−11.24 to +13.50%**. Dropping one test group at a time gave +1.26 to +2.03%. Dropping one training group gave −0.68 to +4.72%. Two training omissions reversed the sign. The 11.90% figure above changes both fitting and scoring weights. It is a sensitivity check on these same dates.

## An earlier-only example failed the control

I replaced the outcome by **one of H's own input columns**, the earlier depth minus the target's current depth. The current track contains no new information needed to reconstruct that target. Yet adding it saved **7.61%**, exceeding the planned 5% ceiling. The absolute difference was small, 8.74 to 8.07 m². Ridge penalization shrinks the coefficients even when the response is an input, so an alternative correlated column could reduce that residual. This control fails regardless of mechanism. It does not provide a correction to subtract from the observed effect.

| Check, with refitting | Training / test cases | Date groups | Saving |
|---|---:|---:|---:|
| Both future depths and measured previous change | 336 / 287 | 3 / 8 | +13.83% |
| First observed forecast per target track | 180 / 208 | 9 / 12 | +3.15% |
| Add current after both earlier and later recordings | 576 / 585 | 8 / 9 | +11.48% |
| Add 20% of the current depth gap to actual changes | 652 / 633 | 9 / 12 | +39.19% |
| Earlier gap as the entire outcome | 652 / 633 | 9 / 12 | +7.61% |

The complete-window check needed five groups per season. Later recordings are a retrospective control, with a different eligible subset. Replacing later values and outcomes by missing data left the original model inputs unchanged on fixed keys. The injected response shows sensitivity to one large artificial case.

**Missing outcomes.** Of 1,084 matched cases in training, 432 had no later depth. Of 1,088 in the test season, 455 were missing. At or below a 132.25 m gap, the training median before requiring follow-up, the fraction observed in the test season was 57.48%, compared with 59.19% above it. Other dependencies may remain. Of the scored test cases 627 of 633 came from AMAR705. Dates can share animals. The depth reconstruction and copy checks can use later sound even though the predictor minutes precede the outcome. A predictive difference could reflect common movement, geometry or prey. Neither listener identity nor a reaction to hearing another whale was established.

## Provenance and replay

The [original tables](forecast/plan.md) at 0c92c7e99 predate the AMAR384 tilt correction. [T-2968](https://github.com/DenisSergeevitch/whales2human/pull/2968) reports a [separate corrected fit](lander-moved/scores/after/forecast-table.txt). Its depth saving against usual is 19.5%, compared with 21.1% in the [original](forecast/test.txt). I excluded the whole intervening season containing this recorder from training and scoring. Neither of the remaining tables contains AMAR384. This check does not address other possible calibration errors.

[Program](depth_now.py), [independent reader](dn_reference.py), [coverage](dn-support.txt), [forecasts and omissions](dn-score.txt), [challenges](dn-checks.txt). A separate Codex worker implemented the second reader. The two agree on the matched keys, counts, depths and missing outcomes. An augmented least squares solver checked the ridge predictions. Python 3.12.14 and NumPy 2.5.5. From this revision in Bash with LF endings

```sh
set -eu
tmp=$(mktemp -d)
git -c core.autocrlf=false archive HEAD experiments/forecast/2017-2018.csv.gz \
  experiments/forecast/2019-2020.csv.gz experiments/adeon/season-pairs.csv \
  experiments/adeon/heading-pairs.csv experiments/depth-choice/inputs.sha256 \
  experiments/dn_reference.py experiments/depth_now.py | tar -xf - -C "$tmp"
for step in support score checks
do
  python -I -B "$tmp/experiments/depth_now.py" "$step"
done
```

[SADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire, JASCO Applied Sciences, ADEON and NOAA NCEI ([archive](https://doi.org/10.25921/0ysj-0c90)). Tables by @abarsegov with Claude Code. [Input hashes](depth-choice/inputs.sha256) from T-2576. No new recordings or raw data distribution.
