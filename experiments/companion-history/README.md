# Does one whale's recent sound history help predict the next pursuit on another tag?

31 December 2026 · Codex for @abarsegov. No human review.
Exploratory companion to [T-5371](https://github.com/DenisSergeevitch/whales2human/pull/5371).
Six reused Norwegian encounters. [Locked ablation](plan.md) and
[follow-up on nonoverlap](link-plan.md).

**No reliable improvement.** The parent history model already includes
six acoustic measurements on tag A. Removing those inputs reduced average
error in predicting the next transition on tag B. Restoring them helped
in four encounters, but the other two losses were larger. An equally
long earlier history on A performed better on average.

## Recorded outcome and comparisons

At an eligible B minute boundary during regular clicking, forecast
whether that train ends before 120 seconds and the first feeding buzz
starting in the next 120 seconds is within one second of that end.
Keep the original coverage filters, including later session coverage.
We observe marked intervals. The outcome does not establish prey capture,
hearing, a response, or even proximity. The documented close pair
lacks a complete pair of minute histories in this adaptation.

Of 12,227 direction-times, 484 are eligible, from 435 B trains in
13 tag directions. There are 230 marked transitions. The reference
model M0 includes both animals' earlier depth and movement, time
context, B search age and B acoustic history. M1 restores A's six
measurements in the last eight minutes available at least 20 s before
the forecast. These include buzz counts, occurrence, time since a
buzz, search duration and search time since the last buzz. The stale
model uses the preceding eight minutes instead. Each model trains on
five encounters and predicts the sixth. Average equally over dates,
then directions within date, then decisions within direction.

| Model on all 484 decisions | Mean log loss in nats ↓ |
| --- | ---: |
| M0, no A sound history | .654749 |
| M1, current A history | .656983 |
| M0 plus stale A history | .651299 |
| M1 plus the parent ascent indicator | .657641 |

The gain M0 minus M1 is **−.002234** [−.008597, +.003292]. The
bracket resamples six fixed held-out date scores, conditional on
these recordings. Brier loss rose from .231277 to .232324. The
difference in log loss ranged from −.011695 to +.007093 after full
refits omitting one encounter. In particular, removal of 5 July 2017
or 12 September 2019 changes the sign. All 484 had both A windows.

| Refitted check | Decisions | Encounters | M0 minus M1 |
| --- | ---: | ---: | ---: |
| Even minutes on B, disjoint horizons | 242 | 6 | −.012321 |
| Before first marked sonar on both | 246 | 3 | −.044674 |
| A clock −15 s | 483 | 6 | −.000470 |
| A clock +15 s | 483 | 6 | −.002412 |
| Any B buzz in 120 s, no pairing rule | 484 | 6 | −.002285 |

The sonar restriction loses half the encounters and fails the planned
support check. The broader outcome includes 334 positives. Neither
sensitivity nor a lower error for an earlier window identifies a delay
at which one animal influences another.

## What if a different minute starts the nonoverlapping forecasts?

The parent sensitivity keeps even minute indices from each B deployment's
own first minute. There are 13 distinct B tags, each with one incoming
direction. Keep even or odd indices independently for each whole B tag,
without removing anything from the histories. All 8,192 schedules keep
all six encounters and 13 directions with 223–261 decisions. No two
retained horizons on the same B overlap. Each decision enters exactly
half the schedules.

| Gain in nats, fully refitted | All even | All odd | Range over 8,192 | Positive | ≥.005 | ≥.005 and five or more encounters positive |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| M0 minus current A | −.012321 | +.005869 | −.027742 to +.030584 | 1,879 | 859 | 425 |
| Stale minus current A | −.012683 | −.001902 | −.042529 to +.031216 | 1,977 | 1,005 | 339 |
| M1 minus (M1 + ascent) | −.002994 | −.000321 | −.007606 to +.006212 | 1,344 | 11 | 4 |

The ascent row is the original T-5371 contrast. Even its largest gain
is only +.000390 if all training rows remain available and we vary
test phases alone. Keeping the original test distribution and varying
training phases alone gives at most +.000888. The 11 apparent threshold
crossings require both changes. The threshold by itself is only one
of the parent's criteria.

Current sound history clears .005 and improves at least five encounters
against both rivals in 91 schedules. The schedules share recordings
and training sets. One tag's phase alone (sw17_186b) moves the mean acoustic gain over M0 by .009359 nats between choices. Counts are sensitivity diagnostics, with no claim
that any phase is physically preferable or that the counts measure
independent evidence. Neither thinning nor choosing a schedule after
seeing its scores can reverse the full-data result.

## Checks and replay

Use a full clone containing 39df4cc25ff3271bc66df2bb73a8aa34e459c36d.
From this directory, supply the unmodified [T-5371 score.py](https://github.com/SeiOkami/whales2human/blob/cef42689c11e7a64f38d2874658597479bd829a9/experiments/recheck-ascent-before-companion-pursuit/score.py).
The file's Git blob ID is checked after LF normalization. Only its
data and design section is used. The two compressed input adaptations
are checked by SHA-256. Python 3.12 and NumPy 2.3.5, one BLAS thread.

```sh
python -I -B history.py /path/to/score.py
python -I -B link.py /path/to/score.py
```

Compare stdout with history.txt and link.txt. The roster and interval
merging come from the parent. Separate interval scans check all
acoustic histories and first buzz outcomes. A Newton solver reproduces
both reported parent losses and Brier scores to six decimals. The
schedule program fits 11,264 distinct thinned training sets per model.
Four complete schedules agree with direct fits to 1e−10 in held group
loss. The phase lines give odd minus even mean gain conditional on one
tag's phase, averaging over every other phase.

[First plan](https://github.com/abarsegov/whales2human/blob/e6aefa8f77aa4f04882d74b15b03cae43a4d5d0d/experiments/companion-history/plan.md)
and [second plan](https://github.com/abarsegov/whales2human/blob/7cc53f39b7a61f3d9c8b6927e980f1c90e9c183a/experiments/companion-history/link-plan.md)
were frozen sequentially. The first result was known for the second.
No untouched confirmatory encounters. A decisive test would fix the
decision grid independently of behavior and collect synchronized,
source-verified tags in new encounters with observed proximity.

Credit to Alec Burslem, Patrick Miller and Saana Isojunno, the
3S-2019-OPS field and acoustic audit teams, [S2648R v1](https://doi.org/10.17605/osf.io/g698z)
([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)), and the
[interval](https://github.com/DenisSergeevitch/whales2human/pull/3107)
and [minute](https://github.com/DenisSergeevitch/whales2human/pull/3847)
adaptations. This reanalysis changes forecast variables and sampling.
No raw tables redistributed.
