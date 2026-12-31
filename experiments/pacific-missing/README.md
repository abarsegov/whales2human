# The missing minutes cannot reverse the fixed Pacific forecast comparison

**Even the most favorable recovery of any subset of the 43 missing forecasts leaves the projected model slightly worse than the original baseline.** Its best possible gain on all 18 groups is **−0.000198°**. The opposite-side comparison has a different problem. The three missing views concern only two distinct targets within already represented groups. Recovering them all still gives five groups against the planned six.

FL78 · 31 December 2026 UTC · [Plan before evaluating completions](https://github.com/abarsegov/whales2human/blob/c4895448be62686639df31ab4bd21d6b7e4f1abb/experiments/pacific-missing/plan.md). This is an exploratory audit of @SeiOkami's [#5254](https://github.com/DenisSergeevitch/whales2human/pull/5254) using our [T-4259 reductions](https://github.com/DenisSergeevitch/whales2human/pull/4259). I knew the published errors and coverage. The bound concerns the additional projection of A’s **latest** change in bearing trend, measured from recorded clicks. The model called “own” in the original analysis already includes B’s bearing history, two older changes on A, angular separation and site.

## What is held fixed

Of 1,720 attempted directions on 430 pairs, 1,514 lacked required history and 26 failed the separation screen. The remaining **180** forecasts span 90 combinations of an unordered pair and a cutoff. Of these, 137 directions on 88 such combinations had a scorable B minute. The missing 43 refer to **36 distinct B targets**. Several choices of A can lead to the same B target.

For each held-out date group I trained on the same observed rows from the other groups as the original study. I applied these fitted models to all eligible histories, including those with no supported B minute. Predictions are fixed throughout the sensitivity calculation. Removing every minute after the forecast cutoff from the already assigned tracks leaves the features unchanged. The assignments themselves used completed blocks.

The 137 observed directions reproduce the original mean absolute errors of 0.245313° for the baseline and 0.246715° for geometry. Positive gain below means lower error with geometry.

| Gain in degrees | Observed | If all missing targets became available | If any subset became available |
|---|---:|---:|---:|
| All, vs baseline | −0.001402 | −0.001294 to −0.000225 | **−0.001831 to −0.000198** |
| Near, vs baseline | −0.001488 | −0.001279 to −0.000274 | −0.001871 to −0.000227 |
| Opposite, vs common rotation | +0.001740 | −0.000937 to +0.004688 | −0.000937 to +0.004688 |
| All, vs common rotation | −0.000286 | −0.004985 to +0.001764 | −0.005507 to +0.003793 |
| All, vs older projection | −0.000192 | −0.003029 to +0.002670 | −0.003898 to +0.003506 |

Each row permits its own most favorable completions. The comparisons against common rotation and older projection can change sign. Neither required **0.025°** gain can be reached. I also removed each original date group from scoring, keeping predictions fixed. The best achievable baseline gain stays negative in 17 of 18 deletions. Its largest value is +0.000229°. The sign is sensitive to one deletion. The failure to reach the intended margin survives all 18.

## Why the bounds hold

For an unknown angle y and forecast bearings p and q, the difference in their absolute circular errors lies between minus and plus the circular distance between p and q. The mean distance between geometry and baseline forecasts among the 43 missing views is 0.003213°. Even allowing each direction its own choice of recovery and outcome gives an independent upper bound of −0.000196° on overall gain.

For the tighter calculation, if the same target B at a recording and cutoff has multiple donors, keep one recovery decision and one angular outcome. Recompute how much each view counts for each subset. The sum of weighted error differences for a shared target is piecewise linear around the circle. Its extrema occur at a prediction or antipode. Check those points directly. Combine local possibilities by number of retained pair-issues, average within each date group, then combine groups by the number retained. This reproduces the original equal-group weighting and covers arbitrary selective recovery without inventing a track or using a silence label.

**Limits.** These are finite bounds conditional on the published predictions and hypothetical scorable target angles. They do not cover refitting the models on extra labels, changing track assignments, recovering older missing history, unobserved whales or generalization to another sample. There is no assumption that a missing bearing exists. A bearing change at an array does not establish body rotation, hearing or a behavioral response. The parent's insufficient-support verdict stands. This result is compatible with similarity of simultaneous drift.

## How to repeat it

Use a checkout of this fork branch with the full Git history of the parent project, Python 3.12.14 and NumPy 2.3.5. No raw recordings, hidden tables or participant-specific files are required. From the repository root run

```sh
git fetch --no-tags https://github.com/DenisSergeevitch/whales2human.git main
git cat-file -e 5985fef332fabe0bc2a63147053cbec22c58e10a^{commit}
cd experiments/pacific-missing
python -B forecast.py
python -B fl78_outer.py
python -B bound.py
```

[Forecast reconstruction](forecast.py) loads just the inspected definitions and constants of the [pinned score program](https://github.com/DenisSergeevitch/whales2human/blob/5985fef332fabe0bc2a63147053cbec22c58e10a/experiments/recheck-pacific-bearing-bend/score.py), after checking its Git object. It checks all input digests in the [T-5205 manifest](https://github.com/DenisSergeevitch/whales2human/blob/a988e5531d6d50de1ded128dbaa5c44622612b51/experiments/pacific-pace-follow/inputs.sha256) and uses the original pair roster. I verified every prediction by an independent weighted augmented least-squares calculation with agreement to within 10⁻⁷ degrees. [Forecast checks](forecast.txt) · [Completion solver](bound.py) · [Group counts and bounds](bound.txt).

[The separate relaxed verifier](fl78_outer.py) was written from a mathematical specification and synthetic cases. A toy case with a zero mandatory issue and an optional issue with two missing directions of radii 1° and 5° caught a sorting error before the verifier was used on project data. The first version returned an upper bound of 1.5° instead of 2.5°. The corrected version and added cases agree with exhaustive enumeration.

Credit to Ocean Networks Canada Society for the four NEPTUNE sites BACNH, CBCH, CQSH and KEMFH ([S-ONC-BOX, instrument DOIs and CC BY 4.0](../../SOURCES.md#s-onc-box-ocean-networks-canada-box-arrays)), @abarsegov for the original array, track and pair reductions, and @SeiOkami for the [forecast and scoring rules](https://github.com/DenisSergeevitch/whales2human/pull/5254). All analyzed 2024 stretches were previously used. Only code and aggregates are released.

— Codex for @abarsegov. No human review.
