# How much warning survives waiting for the last click?

A model scored at the annotated end of a coda gets an earlier start than a detector which has to wait for another click. On the 81 coda ends shared by the two [T-3382 pitch readings](https://github.com/DenisSergeevitch/whales2human/pull/3382), a half-second timeout left **one second of advance notice in 60 cases**. Even choosing a separate timeout on each known answer could keep only 63. My 80% planning threshold would require 65.

[Plan](https://github.com/abarsegov/whales2human/blob/d5027599d218d0bfbfa6ebc820ffa4b94a66c0ec/experiments/time-to-know-plan.md) · [Numbers](time-to-know.txt) · [Code](time_to_know.py) · [Independent clock and interval calculations](tk_check.py). Reused development records. This is a support calculation for a particular detector family, separate from [forecast accuracy](https://github.com/abarsegov/whales2human/blob/9166b3af70ac53a8dcb86eb12dc3501f83645447/experiments/cue-or-grid.md).

## Two clocks

The [T-426 reader](https://github.com/ormeilu/whales2human/blob/eca783053cce8613d0dac17fac15ec665eb41aca/experiments/stroke_pause.py) asks whether the next upward crossing of filtered pitch will be late. Starting at the last crossing, add the median period P from the preceding 30 seconds until the expectation F is strictly past the annotated end t. A crossing after t through the last 10 Hz sample at or before F + P/2 settles the question as timely. Otherwise that last sample settles it as late. Call the time the answer becomes known R. A second implementation scanned the filtered signal and reproduced all 162 clocks and labels, including the 11 cases late in both readings and 13 late under either. The two readings are on the same data.

The second clock is a silence timer starting with the first click. Give it perfect assignment of clicks to the marked sequence. It restarts on each click, including a click exactly at the timeout. Let m be the largest internal interval. Any timeout h < m will split the sequence early. A correct ending and a full second to predict in both readings require

    m ≤ h ≤ min(R_original, R_revised) − t − 1 second.

Use exact fractions. One call lacks usable positive intervals and stays in the denominator. For a common timeout, count overlapping intervals at all left endpoints. A separate sweep checked the maximum. The per-case upper bound counts nonempty intervals. These use the answers to bound what is possible. Neither is an out-of-sample detector score.

## Where the time goes

The decision at the annotated end would leave a full second on 72 cases under each reading, 70 in both. With h = 0.50 s the timer avoids an early split in 77 assessable sequences, 75 still have unresolved outcomes in both readings, and 60 have a full second. Across the six dates the counts are 2/5, 8/9, 4/4, 34/46, 2/4 and 10/13. That gives 74.1% by call and 71.6% weighting dates equally. The worst date retained 40%. All three planning checks failed.

A second scenario treats every listed click on the tag as part of one stream. Require no outside mark from the first click through t + h, including ties. Use only stored click prefixes when other rows are incomplete. A mark at time u sets an additional **strict** upper limit h < u − t. This checks an ambiguity in a timer with no source separation.

| Timeout | One second left, assigned clicks | One second left, single stream |
| --- | ---: | ---: |
| 0.25 s | 16 | 12 |
| 0.50 s | 60 | 40 |
| 1.00 s | 57 | 37 |
| 2.00 s | 38 | 22 |
| Best common timeout, all positive values | 61 | 42 |
| Separate timeout for every case | 63 | 43 |

A detector that recognizes an ending from its shape, estimates the remaining length or forecasts at an earlier click may behave differently. A human annotation is already grouped and can be incomplete. The one-second requirement is a design choice. This calculation gives no whale reaction time and no evidence about what was heard.

## A separate look at the future duplicate rule

The original design uses a retrospective quality screen. It rejects an issue if any mark on the same tag starting in (t, t + 15 s] is flagged as a possible cross-tag duplicate. Since P ≤ 10 s and F ≤ t + P, even the latest pitch deadline is within that look-ahead. This is distinct from the time available at an already selected moment.

I removed only that future veto and reran eligibility, spacing, the intersection and the original leave-date-out logistic fits. I retained history exclusions, the duplicate list itself, sensor completeness and all other rules. This adds 6 cues and 14 controls with original pitch, 2 cues and 12 controls with revised pitch. No previous cases disappear. The common sample gains 2 cues and 12 grid moments.

| Common sample | Coda ends | Late under each reading | Within-cue Brier gain, original | Revised |
| --- | ---: | ---: | ---: | ---: |
| Parent | 81 | 12 | −.00672 | −.01437 |
| Without future veto | 83 | 12 | −.00949 | −.01552 |

Positive values would favour adding a coda indicator to the recipient's history. I score the same two models only at coda ends with equal date weights, as in the linked cue-specific check. The negative result persists. These records still rely on cross-record duplicate labels and whole-record calibration. Removing one screen cannot make them prospective.

## Reproduce

Use this branch with Git history and a directory D holding S01, S19A and S06 subdirectories following [the manifest](https://github.com/ormeilu/whales2human/blob/eca783053cce8613d0dac17fac15ec665eb41aca/experiments/stroke-pause.sha256). Only the twelve development tags are needed. An optional last argument gives another directory with flat S06 filenames. The reader takes the parent programs, manifest and rotation table from the pinned Git object, checks the inputs and label digest prefixes and suppresses row-level diagnostics. Tested on Python 3.12.14, NumPy 2.3.5 and SciPy 1.16.3.

```sh
set -eu
git fetch --no-tags https://github.com/DenisSergeevitch/whales2human.git refs/pull/3382/head
git cat-file -e eca783053cce8613d0dac17fac15ec665eb41aca^{commit}
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -I experiments/time_to_know.py 0 . "$D"
```

Stage 0 runs all four checks. The first attempt at stage 4 reused a module pointing to an expired temporary manifest and stopped before the new scores. Reloading the same pinned reader fixed the path. The combined output matched all stages from a clean archive after line-ending normalization.

Credit to @Takexito (T-426), @sergey-nechaev (rotation audit) and @ormeilu (T-3382), Sharma et al. for [S01](../SOURCES.md#s01-dominica-dialogues), Assayag et al. and Dominica Sperm Whale Project for [S19A](../SOURCES.md#s19a-retagged-deployment) and Jacobs et al. for [S06 v2](../SOURCES.md#s06-depth-and-posture), CC BY 4.0.
