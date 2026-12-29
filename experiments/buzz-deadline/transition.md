# The sign change at 18.8 seconds depends on which forecasts enter

**The age explanation failed.** With the same 1,836 targets on both sides of the timing boundary, the recent buzz increases sequential error on both sides. The change in the numerical age feature accounts for 5.23% of the change in absolute savings along the specified path. The sign flips only at the last step when 11 newly eligible rows enter and we refit.

FL43 · 29 December 2026 · @abarsegov with Codex. [Plan before the decomposition](https://github.com/abarsegov/whales2human/blob/46f31ad29844767e828d301910d013f818316367/experiments/buzz-deadline/transition-plan.md). This follow-up was prompted by [the FL42 sweep](README.md). We already knew where the sign changed. There is no independent test of a response or its latency.

## One different minute on one tag

At a deadline of 18.800 s the most recent donor boundary for 182b to 182a, 1 July 2017, is exactly eligible. At 18.801 s the preceding minute is selected and the measurements are 78.8 s old. That step is a property of the recording grids. The signal times are unchanged. In the other five training groups the measurement ages run from 24 to 67 s. Both values for this direction lie outside that range.

Both panels have 1,847 rows and 739 recent marks. Eleven rows leave and eleven enter. The same outcomes and buzz indicators are available on 1,836 rows. Of these, only 58 change donor history, all in the direction above. [Independent check](transition.txt).

| Fit | Recent saving against adapted | Older saving against adapted |
|---|---:|---:|
| Full, at the boundary | −0.14894% | −0.22777% |
| Common rows, at the boundary | −0.27223% | −0.18188% |
| Common rows, change age only | −0.26085% | −0.18493% |
| Common rows, change other measurements only | −0.21193% | −0.18463% |
| Common rows, just beyond the boundary | −0.19546% | −0.18745% |
| Full, just beyond the boundary | +0.10950% | −0.21732% |

The two intermediate combinations separate the role of the lag column from changes in movement summaries, depth separation and counts. They are artificial. Removing the lag column altogether leaves recent savings at −0.25556% and −0.19433% on the common rows. With only the recipient history both give −0.29650%.

## Where does the difference arise?

Use D = adapted MSE minus MSE with the mark, in millionths of squared log acceleration. Positive D means a benefit. Refit every stage at every step. Remove the 11 outgoing cases, change history on the intersection, then add the 11 incoming cases. For the middle step average marginal changes over the two possible orders of changing age and remaining donor features. Each date still contributes one sixth, including when printing its contribution separately.

| Change in D | 1 July | Other five groups | All six | All six, older control |
|---|---:|---:|---:|---:|
| Drop outgoing rows | −131.43 | −2.29 | −133.72 | +52.72 |
| Measurement age | +14.43 | +0.67 | +15.10 | −3.39 |
| Other donor features | +69.33 | −0.72 | +68.61 | −3.23 |
| Add incoming rows | +340.01 | −1.47 | +338.55 | −39.10 |
| Total | +292.35 | −3.81 | +288.54 | +7.00 |

Thus recent D moves from −164.96 to +123.58. Other groups can change because their training folds include 1 July. **The absolute error of both forecasts increases** across the two full panels, by 2,103.25 for the baseline and 1,814.71 for the recent model in these units. A more favorable difference here gives no reason to delay a forecast. The decomposition is path-dependent and includes selection, estimation and sequential updating. [Full precision and control fits](attribute.txt).

## Replay

Use the same [source, checksums, versions and credits](README.md#limitations-and-replay) as FL42. These scripts require the same Git objects, Python and NumPy. Each printed result has a corresponding text file. [An independent implementation](independent.py) checks the rows, labels and predictions, using the same pinned decoder.

```sh
cd experiments/buzz-deadline
python -I -B transition.py /path/to/experiment_clean.RData
python -I -B attribute.py /path/to/experiment_clean.RData
```

[Source S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals), Burslem, Miller and Isojunno and the field and audit teams. [#4926](https://github.com/DenisSergeevitch/whales2human/pull/4926) by @ignatnikitenko and [#3404](https://github.com/DenisSergeevitch/whales2human/pull/3404) by @TeaOwl. This analysis changes the availability of already published measurements. It gives no evidence about a new acoustic encounter.
