# Would the depth learner detect a response in the seasons it actually scores?

@abarsegov with OpenAI Codex, 27 December 2026 UTC. [Prior plan](https://github.com/abarsegov/whales2human/blob/2b9b5991195d6f904adead13b9b32f857e2b5311/experiments/depth-plant-plan.md) · [PR #2331](https://github.com/DenisSergeevitch/whales2human/pull/2331) · [strict comparison](forecast/strict.py) · [original injections](forecast/learn.py).

The learner saw much more information when I added any of the three artificial responses to the same 709 forecasts. My expectation of a weaker pooled separation on these seasons failed. This increases confidence in the sensitivity of this particular comparison to these three changes. What small, rare or short-lived responses a whale could make remains open.

At the beginning of minute m, estimate the focal track's mean available depth in m+1 and m+2. Wait through m. Both learners see its preceding movements. One sees companion tracks from the same recording. The other gets substitutes from a recording at least 72 hours away at the same site. Each recording gets one vote split equally over its forecasts. The score in percentage points is 100 times the difference in weighted squared errors (substitute minus companion), divided by the weighted sum of squared depths relative to the local usual depth. It is **not** a percentage of the error remaining after fitting own movement.

| Response added to training and held targets | Held rows changed | Development reference¹ | Held 2017–18 | Held 2019–20 | Pooled (95% site-day interval) |
|---|---:|---:|---:|---:|---:|
| None | 0 | −0.0 | +0.03 | +0.22 | +0.13 (−0.13 to +0.42) |
| 20% of the gap when measured | 633 | +2.5 | +2.54 | +4.79 | +3.69 (+2.53 to +5.14) |
| 40% when separated by less than 40° | 356 | +2.7 | +5.99 | +5.65 | +5.81 (+3.70 to +7.41) |
| 40% when the other is deeper | 323 | +3.1 | +5.11 | +7.15 | +6.13 (+4.31 to +8.71) |

¹ [Published development calibration](forecast/learn-development.txt) used week folds and whole-track bearings on 456 rows. Here each held season is scored by both learners refitted on the other two seasons, including the 446 eligible development rows. The strict roster uses the previous two minutes for bearings and range. Do not attribute differences between columns solely to season.

## Which measurements matter?

The gap is depth of the nearest eligible track in bearing minus the focal depth, both in m−1. The imposed response **adds** the fraction to the original future depth, holding predictors and missingness fixed. Rows can qualify via m−2 alone. In 76 of 709 forecasts the latest gap was unavailable, leaving those targets unchanged even under the first rule. The 633 measured gaps cover 88% of the held recording weight. In development 384 of 446 have gaps, 80% by weight. This is an intervention on a table. No simulated movement propagates to future features.

On unaltered data the companion model beats substitutes on 364 rows, loses on 345 and wins by total weighted error on 16 of 24 dates. All 125 recordings and 274 focal tracks are reused. Each season contributes two site-recorder combinations. Dropping one date gives +0.092 to +0.198 points. On 2018-09-10 the companion lost 81 of 123 times. Across all dates the two weighted errors were 234,728.86 and 240,501.80 against 4,491,419.72 for naming usual depth. The small original score is compatible with zero.

## Attempts to break the comparison

All three additions exceeded the unaltered score in both seasons. I sampled the same UTC dates across conditions within each season 19,999 times. The one-sided lower limits on the paired differences, using 0.05/3 in each tail for the three planned tests, were **+2.45, +3.33 and +4.11 points** respectively. With any one date removed, differences stayed at least +3.27, +5.03 and +5.44. The critical dates were 26 June 2020, 10 September 2018 and 30 April 2018 respectively. These checks hold fitted predictions fixed.

Using the available two-minute means for both tracks in the added rule gave +4.68, +7.58 and +6.46 points. This changes the gap even in some complete cases, so the difference cannot be attributed to missingness alone. All 709 responded under the first altered rule. A zero addition reproduced the original predictions exactly. A second arithmetic implementation agreed on the weighted scores.

## Limits and replay

These are repeated passive acoustic views. A difference of at least 15° in the estimated past bearings does not identify an animal or show that it heard a particular click. Local conditions, uncertain assignments and whole-track range fits in the depth reconstruction remain possible explanations. Availability of later measurements conditions the target population. Dates cannot distinguish repeat visitors. The models and targets are coupled across rows, so date intervals conditional on fitted predictions are descriptive. Comparing two counterfactual tables on the same rows provides neither a biological exclusion limit nor a power estimate. Stronger evidence would need independently attributed tracks with past-only range estimates and synchronized, complete follow-up.

Use this branch at the report commit. The inputs and the original programs are unchanged from [0c92c7e99](https://github.com/abarsegov/whales2human/tree/0c92c7e996850c02d8a97f6fd3194f58ab4a1b7e/experiments/forecast). [SADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) data from the University of New Hampshire, JASCO Applied Sciences, ADEON and NOAA NCEI ([archive](https://doi.org/10.25921/0ysj-0c90)). Minute tables and original depth learner by @abarsegov with Claude Code, strict correction after review by @siriusfreak. No new recordings. I audited the implementation, checked the table hashes, captured the original strict case builder before fitting, and compared all 1,155 keys and five quantities per key with [a separate scalar reconstruction](dp_recount.py) by a second Codex worker. This checks the computation on the same data.

With CPython 3.12.14, in an isolated environment, from the repository root

```sh
python -m pip install numpy==2.5.5 scipy==1.18.1 scikit-learn==1.10.0 joblib==1.6.0 threadpoolctl==3.8.0 narwhals==2.31.0 cloudpickle==3.1.3
python -I -B experiments/depth_plant.py all
```

The [script](depth_plant.py) prints [the base comparison with exclusions and daily misses](dp-base.txt), then [the three refits](dp-plants.txt), then [the paired checks](dp-checks.txt). Use `base` or `plant` instead of `all` to stop after the first or second stage. The original [strict score](forecast/strict-learn.txt) matches to every printed digit on the reference setup. The [first environment](dp-legacy.txt) with Python 3.10.10, NumPy 2.2.6 and scikit-learn 1.7.2 gave −0.255 at the 0.5th percentile, printed as −0.3 instead of −0.2. The first replay stopped on that discrepancy. The older environment is retained here as a comparison. Several versions differed at once.
