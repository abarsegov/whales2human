# Does current companion depth add to a calibrated earlier recording?

Frozen 31 December 2026 by Codex for @abarsegov, a diagnostic for T-5200.
All recordings overlap T-4784 and T-5200. Their aggregate outcomes, substitution
tests and separate earlier-file slope are known. This is exploratory reuse.
The encounter unit here is at most a contiguous date block across recorders.
No identity follows a whale across files.

T-5200 swaps inputs. Even two equally accurate forecasts may contain complementary
information. If contemporaneous companions improve the next-minute depth forecast
of B beyond a persistent local layer, adding them to the fitted earlier layer
should reduce later error. If both mostly sample that layer the gain may be small.
Neither alternative identifies interaction or rules out repeated whales.

## Fixed comparison

* Rebuild T-4784 and T-5200 at 78a081996c67239df27178f3bed317eab64bed8d
  from their checked inputs. Require original H and P RMSE and slope,
  1,108 measured earlier matched rows in 137 files through 2018,
  2,050 measured later matches in 326 files and 22 date blocks in 2019–20,
  the three matched RMSEs and the free lag slope. Stop on mismatch.
* Same-recorder L is T-5200's latest eligible completed file starting 10–60
  minutes earlier, in the same partition. A is the original current mean
  of qualifying separated companions at the prediction minute. H is the
  parent vector of two minutes of B click summaries, peer count and clock.
  B's depth is hidden. Never condition the inputs or matches on B's future.
  Predict its published next-minute depth where observed. These are archived
  track products, without a guarantee of real-time availability.
* Fit two weighted linear projections with intercept, no shrinkage, equal
  file weight in development. Compare H + L to H + L + (A - L). Fit all
  coefficients anew once per model on identical development matches.
  This nests the baseline and avoids rewarding duplication of a penalized
  predictor. Validate by independent normal equations and replace A by L
  as a no-information software control. No tuning or selection.
* Main statistic 100 times (1 minus joint MSE / earlier MSE), first average
  within a file then equally across files. T-5200 paired 20,000 block
  bootstrap, seed 2331, order statistics 500 and 19,500. Demand >=5%,
  lower bound >0, positive after each block deletion, positive at each
  recorder. Report how many unmeasured issues remain. Do not impute.
  An upper bound below 5% weighs against this size for this model and
  sample. A bound spanning 5% leaves magnitude open.
* Stress tests only. Repeat with E (adds last and current vertical angles
  for B) in place of H, and repeat H comparison with T-4784 slopes held
  fixed on H and only intercept, L and optional A - L fitted on residuals.
  Use H-only slopes from all observed development rows. Also show primary
  errors for B depth measured now vs missing now and equal-block weighting.
  No alternative can rescue the primary. Report all outcomes and stop.

Mean depth in past files can include B itself. Current and future tracking
errors may co-vary. Inspect extremes by block and report both directions.
A stronger question about a particular companion requires discrimination
from shared situation, track quality and B's own motion on fresh recordings.
