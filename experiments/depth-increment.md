# Depth forecasts depend on which dates dominate both training and scoring

DI-01 to 03 · 27 December 2026 UTC · @abarsegov with OpenAI Codex. [Plan](https://github.com/abarsegov/whales2human/blob/123c45eca8094b0bdcdd1e28634945b9a6b3d814/experiments/depth-increment-plan.md) after the [original comparison and failed control](depth-now.md). Exploratory. No new recordings.

A second acoustic track appeared to help more when every recording counted equally. Even after fixing a problem with the model, the estimated reduction in squared error was **11.98% with equal recordings and 1.56% with equal date groups**. Both ranges of uncertainty include a loss. The prespecified test failed. The large difference is a warning about the number of independent dates behind a forecast.

## What the model sees

At the end of a measured minute, predict a hunting track's change in mean depth after skipping the next minute, using the following two minutes where available. H knows the track's own depth, speed and recent movement, plus a comparison from tracks recorded 20–90 minutes earlier. The larger model adds the mean depth of other eligible tracks in the current recording, expressed as a gap to the target. [All matching, coverage and missingness rules](depth-now-plan.md) were kept. The same 652 earlier-season forecasts trained the models and the same 633 later-season forecasts supplied their scores.

With **D**, every date group counts equally and shares its weight among recordings. With **F**, every recording counts equally. In both, each recording divides its weight equally among its target minutes. I changed the weights for training and for scoring separately. The entries are percentages of H's squared error saved.

| Train | Score | Original ridge | After removing the predictable part |
|---|---|---:|---:|
| D | D | 1.64 | 1.56 |
| D | F | 3.67 | 3.50 |
| F | D | 4.10 | 4.10 |
| F | F | 11.90 | 11.98 |

Both changes matter. In the original column, switching training weights first added 2.45 points. Switching them after the scoring change added 8.23. Averaging across both orders attributes 5.34 points to training and 4.92 to scoring, with a 5.78 point interaction. In the last column these numbers are 5.52, 4.91 and 5.94. The interaction describes how the effect of each switch changes with the other. It is already shared between the two contributions.

## Can the extra column help when the whole outcome is known?

Yes, if the fitting rule shrinks the coefficients. For a check I replaced each outcome by the earlier depth gap, an input H already has. Ordinary least squares reconstructed it to less than 0.0000001 m RMSE using H alone. Under ridge, H made small errors. Adding the current gap reduced RMSE from 2.956 to 2.841 m under D and from 4.544 to 4.249 m under F. Those are 7.61% and 12.57% reductions in a small residual squared error **with no additional information required**. These percentages cannot be subtracted from the real result.

I regressed the current depth gap on H with an unpenalized weighted linear fit on training cases alone. For both seasons I subtracted that prediction from the current gap. I then gave the ridge model this remaining part. It is uncorrelated in training, under the fitting weights, with each baseline column. About 63% of the current gap's training variance remained with equal dates and 55% with equal recordings.

This makes a precise check possible. If the outcome is already one of H's input columns, its weighted training covariance with the new column is zero and the new ridge slope should be zero. The largest change in any held prediction across those tests was below 0.0000001 m. Adding twice the earlier gap and a 30 m constant to the current gap also left the revised predictions unchanged. Direct joint fitting gave the same answer. This isolates a linear contribution. It does not remove every nonlinear dependency or prove that a whale used the information.

## Why this does not establish a listener effect

With the revised model, nine of twelve held date groups improved under each weighting. Training on recordings gave a slope of +0.0544 metres per metre of residual depth gap, versus +0.0118 when trained on dates. The groups starting 8 and 26 June 2020 together contributed 8.46 of the 11.98 points with equal recordings. Removing the training group covering 9–11 September 2018 reduced that estimate to 1.42%. Two training omissions reversed the direction for the primary equal-date estimate. Against a model with **own history alone**, the revised combined forecast lost 0.63% with dates weighted equally and saved 16.78% with recordings weighted equally.

I resampled whole groups of dates in both seasons with replacement, using the same draws for the two weighting rules, refitting every step including the projection. There were nine training and twelve test groups. No fit lost rank in 4,000 draws. The 95% percentile intervals are wide.

| Comparison | Saving or difference | 95% range |
|---|---:|---:|
| Equal date groups | 1.56% | −12.15 to 13.47% |
| Equal recordings | 11.98% | −4.33 to 29.70% |
| Equal recordings minus equal dates | 10.43 points | −2.54 to 28.36 |

Adding 20% of the current gap to all measured changes gave 39.32% and 57.84% savings under D and F. This demonstrates sensitivity to a large imposed change. It cannot calibrate power for a real reaction. The primary 5% target, positive lower limit, all omissions and own-only comparison did not pass. Choosing the larger secondary result would overstate the evidence.

The depth estimates use whole-track fits. In the last season 455 of 1,088 matched cases lacked follow-up, 627 of the 633 measured cases came from AMAR705, and identities across dates are unknown. Shared conditions and errors in depth remain plausible. No conclusion about reception follows.

## Reproduce

[Weights](di-weights.txt) · [software control](di-diagnosis.txt) · [date contributions and omissions](di-checks.txt) · [program](depth_increment.py) · [separate implementation](di_reference.py). A second Codex worker computed the eight real-data gains from the same input rows with its own weights and projection. Agreement was within 0.0000001 percentage points. The [underlying roster](depth-now.md) had also been independently reconstructed.

From the branch root in Bash with CPython 3.12.14 and NumPy 2.5.5, preserve LF endings.

```sh
set -eu
tmp=$(mktemp -d)
git -c core.autocrlf=false archive HEAD experiments/forecast/2017-2018.csv.gz \
  experiments/forecast/2019-2020.csv.gz experiments/adeon/season-pairs.csv \
  experiments/adeon/heading-pairs.csv experiments/depth-choice/inputs.sha256 \
  experiments/dn_reference.py experiments/depth_now.py \
  experiments/di_reference.py experiments/depth_increment.py | tar -xf - -C "$tmp"
for step in weights diagnosis checks
do
  python -I -B "$tmp/experiments/depth_increment.py" "$step"
done
```

[SADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire, JASCO Applied Sciences, ADEON and NOAA NCEI ([archive](https://doi.org/10.25921/0ysj-0c90)). Tables from [T-2331](https://github.com/DenisSergeevitch/whales2human/pull/2331) by @abarsegov with Claude Code. [Input hashes](depth-choice/inputs.sha256) from T-2576. No raw data distributed.
