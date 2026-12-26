# Adding the cue lost accuracy at the coda ends themselves

The [#3382 comparison](https://github.com/DenisSergeevitch/whales2human/pull/3382) pools predictions after annotated codas with predictions at eligible grid moments. Could the reported loss conceal a useful forecast at the codas? **No in this sample.** On the 81 shared coda ends, the model with the indicator lost 0.00672 Brier units with the original pitch and 0.01437 after revision. The losses on timely crossings outweighed the savings on delayed ones.

[Plan before decomposition](https://github.com/abarsegov/whales2human/blob/536632b5ba0b7f95eeda1e815cb019a5b359aacf/experiments/cue-or-grid-plan.md) · [Output](cue-or-grid.txt) · [Analysis](cue_or_grid.py) · [Second optimizer](cg_reference.py). The overall results, turnover and influential omission were known. These are exploratory diagnostics on the same development recordings.

## Two ways to average

The target is a late upward crossing of filtered pitch, more than half a cycle past the expected time. The history forecast uses the recipient's movement, depth and recent annotations. Its competitor also sees a binary indicator of a nonwearer coda end. Use the [parent's seven dates](https://github.com/ormeilu/whales2human/blob/eca783053cce8613d0dac17fac15ec665eb41aca/theories/current/stroke-pause.md), fitting the same models on all other development dates. March 19 contributes training controls but has no test cue. Each of the other six dates has equal weight. The Brier gain at one moment is squared error without the additional predictor minus squared error with it. Positive helps.

| Pitch and sample | Cues / controls¹ | Parent gain | Cue part | Grid part | Within cues | Within grid |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Original, all eligible | 95 / 12,890 | +.00006872 | +.00008879 | −.00002007 | −.003530 | −.00002077 |
| Revised, all eligible | 97 / 13,035 | −.00020274 | −.00016748 | −.00003526 | −.008746 | −.00003713 |
| Original, common sample | 81 / 12,369 | −.00003956 | −.00002928 | −.00001028 | −.006720 | −.00001040 |
| Revised, common sample | 81 / 12,369 | −.00023344 | −.00023881 | +.00000537 | −.014366 | +.00000633 |

¹ Total eligible inputs across seven dates, including the training-only controls. Date contributions use the six scored folds.

On each date multiply the mean gain on cues by their fraction of that date's test rows to get the cue part. Multiply the grid mean by the remaining fraction. These parts sum to the parent gain, also after averaging dates. The two rightmost columns instead average the within-group means equally across dates.

This explains the first row. The overall gain is positive while **both** within-group means are negative. A cue has much more weight on some dates. For example on March 2 the original study had 54 cues in 912 moments (5.9%), compared with 4 in 2,902 on April 29 (0.14%). An equally weighted mean of the daily mixtures can have a different sign from either equally weighted group mean. No forecast or training weight changed.

## What happens after a listed coda?

On common moments, the late outcomes contributed +0.01007 and +0.00143, using the full cue count of each date as denominator. Timely outcomes contributed −0.01679 and −0.01579 respectively. Each reading had 12 late cues, with two labels changing in opposite directions. The augmented model won at cues on three of six dates with original pitch and one of six with revised pitch.

Refitting changes every coefficient. To isolate the contribution of the indicator, keep the augmented fit fixed and set that input to raw zero at test cues. The two steps below sum to the within-cue result.

| Shared cue calculation | Original | Revised |
| --- | ---: | ---: |
| Move from the history fit to the augmented fit with indicator off | +.00725 | +.01031 |
| Turn on the indicator in that same fit | −.01397 | −.02468 |
| Total | −.00672 | −.01437 |

The intermediate prediction is a model diagnostic. It cannot represent what the whale would have done without a sound. Subtracting the indicator coefficient divided by the training SD from the cue logit gives the same intermediate probabilities. Grid predictions are unchanged by this switch.

## Sensitivity and scope

- After removing each whole date and refitting, all 14 within-cue results stayed negative. Ranges were −.01372 to −.00137 original and −.02190 to −.00318 revised. The smallest losses occurred without March 2.
- Moving the indicator by half the chronological row count within each tag and refitting cost .000307 and .000256 at those displaced indicators. It preserved the six date counts (5, 9, 4, 46, 4, 13) while scoring other moments. This is a diagnostic, with no assumption that the shifted positions are exchangeable.
- A second numerical optimizer reproduced both sets of probabilities to 10⁻⁸ in 24 folds. Reversing the row order preserved the shared decomposition. The two pitch readings use the same recordings.

The proposed hidden benefit of at least .005 Brier units failed. The original negative shared verdict stands even when only coda ends are scored. This concerns annotated moments and pitch. An upward crossing can depend on movement amplitude and posture. The records do not establish the caller, arrival, hearing or a change in fluke motion. Independent verification requires synchronized encounters with those measurements.

## Replay

Use this branch in a Git checkout. D holds the original directories S01, S19A and S06, with versions and names in [the parent manifest](https://github.com/ormeilu/whales2human/blob/eca783053cce8613d0dac17fac15ec665eb41aca/experiments/stroke-pause.sha256). Only the twelve development tag files are needed. An optional additional argument gives a flat directory for missing S06 files. No reserved dates enter. Tested with Python 3.12.14, NumPy 2.3.5 and SciPy 1.16.3.

```sh
set -eu
git fetch --no-tags https://github.com/DenisSergeevitch/whales2human.git refs/pull/3382/head
git cat-file -e eca783053cce8613d0dac17fac15ec665eb41aca^{commit}
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -I experiments/cue_or_grid.py 0 . "$D"
```

Stage 0 runs stages 1–4 together. The program extracts the pinned reader, audit, source hashes and calibration via Git. It checks both label digest prefixes, counts, original folds and scores before decomposing them. The complete output matched a clean code archive after line-ending normalization. No source rows are included.

Credit to @Takexito (T-426), @sergey-nechaev (posture audit) and @ormeilu (#3382). [S01](../SOURCES.md#s01-dominica-dialogues) from Sharma et al., [S19A](../SOURCES.md#s19a-retagged-deployment) from Assayag et al. and the Dominica Sperm Whale Project, [S06 v2](../SOURCES.md#s06-depth-and-posture) from Jacobs et al. (CC BY 4.0).
