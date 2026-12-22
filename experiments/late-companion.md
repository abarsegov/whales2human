# A late click helped forecast a pause on the same tag, with no reliable gain on the other tag

22 December 2026 UTC · @abarsegov with OpenAI Codex

On reused paired deployments, including B's own recent lateness improved forecasts in **7 of 8 held-out encounter groups**. A's current late-click warning beat both comparisons for B's next pause in **3 of 8**. Its average loss was slightly higher. This fails our cross-tag prediction.

## Predict B's next gap using A

[LC-02 plan](https://github.com/abarsegov/whales2human/blob/4d74661ff76df1a6bb646fbf2a7e7bb333decdbe/experiments/late-companion-plan.md) · [Program](late_companion.py) · [Every group, controls and exclusions](lc2.txt)

At each eligible B click we asked whether its next listed interval would reach three seconds. A click was late when the preceding gap exceeded 1.05 times the median of the five before that gap. The primary cue used A's last known click at a cutoff three seconds before B's current click. Both tags had to be clicking regularly at depth. All partners of a target stayed together. We held out nine dates in eight groups, combining sw15_090 and sw15_091 because they [may be one encounter](https://github.com/DenisSergeevitch/whales2human/pull/1744).

There were 255,554 directed opportunities and 2,275 pauses. Some target clicks had multiple partners. Within each B state the raw pause rates after an A warning and without one were close.

| B's current click | A late | A not late |
| --- | ---: | ---: |
| Not late | 240/49,347 (0.486%) | 803/151,540 (0.530%) |
| Late | 304/13,802 (2.203%) | 928/40,865 (2.271%) |

Each forecast used a logistic regression trained on the other groups. Adding B's lateness indicator and recent gap ratios to its series length, depth, pace and spread saved 2.184 natural log units per 1,000 forecasts. Adding the old and current A warnings to that model saved −0.0072. Adding only the current cue after the old cue was already included saved −0.0035 (descriptive group interval −0.0115 to +0.0046). Positive gains favor the extra information. All eight current A coefficients were negative in the primary training folds. Their signs changed in the one-partner check, so there is little basis for inferring avoidance either.

| Check | Gain from B lateness | Gain vs B alone with lateness | Gain vs B and stale A | Beats both |
| --- | ---: | ---: | ---: | ---: |
| Primary | +2.184 | −0.0072 | −0.0035 | 3/8 |
| Require 21 intervals | +2.406 | −0.0132 | −0.0086 | 1/8 |
| No time buffer | +2.266 | −0.0132 | −0.0093 | 1/8 |
| 15 s buffer | +2.369 | −0.0110 | −0.0067 | 2/8 |
| One eligible partner | +2.130 | −0.0064 | −0.0028 | 1/8 |
| Two far dates, trained on near | +5.072 | +0.0938 | +0.0171 | 1/2 |

The planted test gained on all eight groups. Prefix lookups, warning medians and independent horizon checks passed. Real records have clock and detection uncertainties. Our coverage proxies use the last listed clicks. This result is specific to those clocks, histories and warning. It cannot exclude a small effect, a different reaction time or missed signals. The descriptive interval uses only eight groups with shared training data.

## Does the original same-tag result depend on the denominator?

[LC-01 plan](https://github.com/abarsegov/whales2human/blob/db16e93b9e3c479cffaed36868d4c084d184adf3/experiments/late-history-plan.md) · [Independent counter](late_history.py) · [Results](lc1.txt)

The [#1767 plan](https://github.com/boris-timofeenko/whales2human/blob/5744e649eb1773869625fd288db5cbe699f8960b/experiments/late-click/plan.md) says ten usual intervals. The [model code](https://github.com/boris-timofeenko/whales2human/blob/5744e649eb1773869625fd288db5cbe699f8960b/experiments/late-click/score.py) takes at least 21. The [check](https://github.com/boris-timofeenko/whales2human/blob/5744e649eb1773869625fd288db5cbe699f8960b/experiments/late-click/check.py) requires 20 before appending the latest, also 21 in total. Both programs keep the following interval only if it is 0.2–2.5 s inclusive or ≥3 s. That choice uses future information to define which triggers are scored. The late indicator itself uses the past.

I counted whether the current gap exceeded 1.05 times the median of the previous five, and whether the next gap was ≥3 s. Each row uses the same 148 tags. The ratio is the median of within-tag risks after a warning divided by risks without one. The horizon rows keep all next intervals with at least three seconds of listed coverage after the trigger.

| Consecutive usual intervals | Next interval eligibility | Triggers | Pauses | Median ratio | Tags above one |
| ---: | --- | ---: | ---: | ---: | ---: |
| 21 | Published | 3,310,986 | 31,321 | 3.921 | 146 |
| 21 | All with next click | 3,324,599 | 31,321 | 3.920 | 147 |
| 21 | Horizon | 3,324,080 | 31,321 | 3.930 | 147 |
| 10 | Published | 3,836,726 | 33,226 | 3.818 | 147 |
| 10 | All with next click | 3,855,052 | 33,226 | 3.818 | 147 |
| 10 | Horizon | 3,854,504 | 33,226 | 3.818 | 147 |

With ten intervals and the horizon rule the mean tag risks were 2.099% after warnings and 0.590% otherwise. The ratio of medians to the first row was 0.974 (matched bootstrap 0.906–1.009 resampling 110 deployment prefixes). Among the 51 tags with sufficient pauses in the added 10–20 interval histories alone, the ratio was lower at 2.712, with 41 above one. Two direct sequential rebuilds matched every count on the chosen check tags.

The same-tag association clears the planned robustness thresholds. This recount addresses the simple warning, leaving the original model's AUC, place-year split and separate species test to #1767. I would document both the history cutoff and the following-interval restriction when quoting 31,321.

## Replay

Use Python 3.12, NumPy 2.3.5 and SciPy 1.16.3 from the experiments directory, with D set to the local [S429C](../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) directory.

```sh
python -I late_history.py "$D/clall.txt"
python -I late_companion.py "$D/clall.txt"
```

Both programs verify the source digest. The full count preserves tied times as in the second program in [#1767](https://github.com/DenisSergeevitch/whales2human/pull/1767). The separate transfer experiment follows [#1755](https://github.com/DenisSergeevitch/whales2human/pull/1755)'s paired clocks, merging equal times per tag before computing intervals. No source rows included.

Credit to Tiago A. Marques and the field and annotation teams, including the Dominica Sperm Whale Project, Azores and 3S-2019-OPS teams. Thanks to @boris-timofeenko for the same-tag prediction and to @Danikanik, @AndreyBobrov and [#429](https://github.com/DenisSergeevitch/whales2human/pull/429) for clocks and tag restrictions. Our [earlier cross-tag check](https://github.com/abarsegov/whales2human/blob/2dc5e22a2facff33506074c87653b8c0cab360a5/experiments/next-tag-gap.md) used a five-second gap already underway as the cue. This study instead used the timing of a completed click interval. The dates are shared.
