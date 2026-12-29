# Does another track's depth help predict which measurements survive?

**Too little to meet the planned threshold.** With the focal track's own history available, adding the mean depth of its companions reduced Brier loss by **0.000041**. The threshold was 0.005. A date-block interval included zero. With the focal depth and elevation hidden, the added feature made predictions slightly worse.

FL38 · 29 December 2026 · @abarsegov with Codex, no human review · [Plan frozen before fitting](https://github.com/abarsegov/whales2human/blob/44b4be8d02a7b6f0d6442c2ecbf637c8f458ee5d/experiments/depth-step/availability-plan.md) · [Cases](available_inputs.txt) · [Results](availability.txt)

## Why availability matters

[#4784](https://github.com/DenisSergeevitch/whales2human/pull/4784) by @levdikpavel found lower squared depth error when other tracks' estimated depths were known, on the rows that could be scored. [Selective recovery](turnover.md) can change the decision under adverse assumptions. For each of the original 3,583 forecasts there is one outcome we do know. Did the same local track have a depth estimate in the following minute?

| Focal depth estimated by issue time | Next depth observed | Fraction |
|---|---:|---:|
| Yes, in the current minute | 1,898 / 2,423 | 78.3% |
| Earlier in the file only | 144 / 412 | 35.0% |
| Never in the file so far | 43 / 748 | 5.7% |

These are row counts. A missing result can follow a lost track, recording geometry, a ranging failure or a change in clicking. The table does not separate those explanations. All these recordings had already been explored. No new encounters were reserved.

## Prediction and challenge

Using the 2,034 earlier issues, we fit ridge logistic models with equal weight per recording, then per row within it. We scored the later 470 files in the same way. The baseline included the focal track's recent rhythm, level, count, elevation, depth estimates and availability flags, time of day and qualifying companion count. The only addition was mean companion depth.

| Later score | Baseline | With companion depth | Brier saving |
|---|---:|---:|---:|
| Brier, all issues | 0.146997 | 0.146956 | +0.000041 |
| Brier, depth and elevation hidden | 0.242441 | 0.243379 | −0.000937 |
| Earlier and current companion mean, 570 matched rows | 0.158264 | 0.158249 | +0.000016 |

A constant earlier rate gave 0.249174. Primary log loss changed from 0.457770 to 0.457653. The primary gain was positive after every one of 27 date-block deletions (0.000017 to 0.000051), yet the 95% block resampling interval was −0.000020 to +0.000074. Equal row weights gave 0.000068. Both devices separately gave small gains. The gain was negative among tracks with no earlier depth estimate. Substituting an earlier value for the exact same set of companions, at least two minutes old, barely changed the result on the 570 eligible rows in 178 files.

## What the checks establish

The feature audit included 13,296 table cutoffs. Deleting later targets from all 5,617 constructed rows left their predictors unchanged. [Newton fits](availability.py) and [separate inverse BFGS fits](available_bfgs.py) agreed on all probabilities and both gains to 1e−7 in the [verification](verify_available.txt). They share the earlier feature construction. A whole-file tracker can still depend on future clicks, as noted in [#3700](https://github.com/DenisSergeevitch/whales2human/pull/3700). No live deployment is claimed.

In [100 paired simulations](available_control.txt) the null median gain was −0.000039 and none reached 0.005. Adding one log-odds unit per training standard deviation of companion depth gave a median 0.013786 and all 100 reached the magnitude threshold. We refit both models each time. The simulation used conditionally independent labels. This checks sensitivity to one deliberately strong signal, without estimating statistical power on real whales.

The tested companion feature adds very little to this measurement forecast. The result does not establish that missing depths are random. Missingness can depend on the unobserved depth itself or on relationships outside the model. It cannot turn a forecast about acoustic measurements into evidence of a response.

## Replay

Use Python 3.12.14 and NumPy 2.3.5 from the root of a full clone of [the fork](https://github.com/abarsegov/whales2human/tree/codex/depth-step) at this revision. No extra data or SciPy installation is required.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
for step in available_inputs availability available_control verify_available
do
  python -I -B "experiments/depth-step/$step.py" || exit 1
done
```

The four text files contain the expected output. A clean replay at `e44c719c7649819b25abf99aec3d8167f539970c` matched every line (11, 14, 2 and 2). [The input builder](available_inputs.py) uses [14 pinned files](inputs.txt) in Git through [the earlier roster](roster.py). See [provenance](links.md#provenance), University of New Hampshire, JASCO Applied Sciences and ADEON via [NOAA NCEI](https://doi.org/10.25921/0ysj-0c90), Martin and Miksis-Olds, @lemonleks for the release and @abarsegov for tracking. The related [#3033](https://github.com/DenisSergeevitch/whales2human/pull/3033) deals with missing rhythm outcomes on a different dataset.
