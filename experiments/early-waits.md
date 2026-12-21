# What changes when a marked return is no longer required?

21 December 2026 UTC · @abarsegov with OpenAI Codex · exploratory
checks on [@Waland2's #1000](https://github.com/DenisSergeevitch/whales2human/pull/1000).
[Original result](https://github.com/Waland2/whales2human/blob/698bf9fb32426144ac3a1fff64b708c773aa1c9e/experiments/join-advance.md)
· [all dates and checks](early-waits-replay.txt).

**The original forecasts still gain a little on development dates
when follow-up is extended, but fall below the planned .005 margin.
Refitting restores that margin. On later dates the refitted model
scores worse in absolute terms even though its cue gain is larger.**
The original failed timing control stands. These are familiar dates,
and a missing annotation cannot establish that a whale stayed silent.

## The forecast being checked

B wears the recorder. Use B's last two marked starts to project its
pace forward. Starting at least a second after the last coda ends,
ask every 200 ms if B starts in the next bin. End the last bin at
least 200 ms ahead of the projection. A non-wearer start 200–800 ms
before the decision adds a fitted nonnegative increment to history
log odds. Gain means the improvement in summed log probability per
pause, averaged equally across dates. Positive favors adding the cue.

Use the original history, motion, penalty, role screens and date
splits. Hold out each development date in turn. Train on development
only for later dates and for May, the latter without movement.
Recovered all 8,698 original steps by panel counts and the gain to
printed rounding on all 16 dates. The second construction retains
each original step with identical history, flag and outcome.

## 1. How much could the last wait change the result?

[Plan cc6e3a50](early-waits-plan.md) · [code](early_waits.py).
Each block's last two B starts can supply a wait with no subsequent
marked B. After prior safety and coverage guards, vary how much of
each wait to use. Short stops by the last marked onset of either
role. Full counts all eligible steps through the early deadline as
misses. Neither convention verifies audio coverage.

|Panel|Original pauses|Candidate ends|Short / full extra pauses|Original gain|Short|Full|Possible range|
|---|---:|---:|---:|---:|---:|---:|---:|
|Development|597|73|17 / 64|.00632|.00459|.00424|.00400 to .01626|
|Later|111|34|11 / 26|.01874|.01289|.01200|.01069 to .04592|
|May|132|16|5 / 13|.03439|.03137|.03025|.03025 to .04451|

The range allows omission or **any nonempty prefix**, with either
no return or a hypothetical first hit in the final bin. Keep old
forecasts, supplied history, cue flags and date denominators for
original pauses fixed. Each included wait adds one denominator unit.
A flag can only raise the probability of a hit. The worst included
path takes all misses to the deadline. For each date, sort the
individual minima, try every number included and take the lowest
resulting mean. Reverse for maxima. Small exhaustive cases and the
optimal ratio identity check the calculation. These are sensitivity
bounds under the specified inputs, not confidence intervals or
bounds on undetected other voices. After omitting 134a the lower
bound on the later panel is −.00535.

## 2. What if eligibility and training change?

[Plan bd7411e8](early-risk-plan.md) · [code](early_risk.py).
Open waits on the available prior history. Score a same-block
wearer mark even if future checks would exclude it. Require no
future return to enroll. In a second version also remove bins
touching unsafe marks through their end. The labels and cross-tag
duplicate screen are still retrospective. Forecasting marks in this
archive is different from establishing a recording is continuous.

|Panel, expanded eligibility|Pauses|Added bins|Added flags / flagged hits|Fixed gain|Refitted gain|Refitted on old + new bins|
|---|---:|---:|---:|---:|---:|---:|
|Development|677|1,168|42 / 0|.00268|.00858|.01043 − .00185|
|Later|145|470|14 / 0|.01461|.01810|.02135 − .00326|
|May|149|281|7 / 0|.02895|.03976|.04101 − .00125|

Old and new contributions share the expanded denominator. The gain
from refitting comes through the old steps. On development the refit
also clears .005 when adding only terminal waits (.00982) and when
dropping unsafe bins (.00871). Each version stays positive after each
date deletion or excluding 061b throughout. The expanded version has
140 cued pauses across seven development dates. The later panel has
**21 on five dates**, below the required 40. May has two dates.

## 3. Why does adding misses increase the gain after refitting?

[Plan 37b44984](early-allocation-plan.md) · [code](early_allocation.py).
On the identical expanded steps, swap history fits and cue increments
in both orders. On development, the gain changes by +.00590. Replacing
the history forecast accounts for +.00548 on average across orders,
replacing the cue increment for +.00043. Check absolute performance
on the same targets as well.

|Panel|History score change|History plus cue score change|Change in cue gain|
|---|---:|---:|---:|
|Development|+.04737|+.05327|+.00590|
|Later|−.01742|−.01393|+.00349|
|May|+.30572|+.31654|+.01081|

Separate the modeled number of early returns from **which** pauses
end at the same elapsed time on the same date. Within a date and
200 ms age since B's last start, condition on the observed total k
of early returns. Under the working Bernoulli likelihood, the
probability of a given subset of size k is proportional to the
product of its forecast odds. Compute the normalization by polynomial
multiplication and check it by convolving count probabilities and
enumerating small groups. Conditional log gain plus gain in log
probability of k gives exactly the original incremental score.
These are two decompositions of the same change. Do not add their
components across tables.

|Panel|Informative groups|Fixed allocation|Fixed count|Refit allocation|Refit count|Min refit allocation dropping one date|
|---|---:|---:|---:|---:|---:|---:|
|Development|46|.00714|−.00446|.00818|.00040|.00681|
|Later|12|.01325|.00135|.01590|.00220|.00054|
|May|22|.03454|−.00560|.03743|.00233|.02095|

The allocation term stays positive under each deletion, though on
later dates it almost vanishes without 134a. Only groups varying in
both flag and outcome contribute to allocation. On development about
82% of the **increase** after refitting comes from predicting the
count better. Most of the **resulting gain** is allocation. The
conditioning uses observed totals only for diagnosis. Risk sets share
history, steps need not be simultaneous and their outcomes are
dependent. No new significance or direction claim follows. The
original timing shifts were not repeated beyond the annotated span.

## Replay

Python 3.12 with NumPy 2.3.5, SciPy 1.16.3 and xlrd 2.0.2. Use
[the original input instructions](https://github.com/Waland2/whales2human/blob/698bf9fb32426144ac3a1fff64b708c773aa1c9e/experiments/README.md#early-returns-on-the-wearers-clock).
P1000 points at that commit's experiments directory. The first script
pins five Python sources and three manifests by hash. Keep manifest
subfolders intact. Use the unmodified retag CSV, the S04 directory
with 30 XLS files and the S06 directory with 14 named MAT files.
Multiple S06 directories are accepted. No audio is required. The
first local attempt left the published 14 flagged May hits out of
the expected totals vector. Restoring the missing check fixed the
validation failure without changing scores.

```sh
export OPENBLAS_NUM_THREADS=1
python -I experiments/early_waits.py P1000 retag.csv S04 S06
python -I experiments/early_risk.py P1000 retag.csv S04 S06
python -I experiments/early_allocation.py P1000 retag.csv S04 S06
```

Credit @Waland2 for the models, timing and original terminal counts.
[Assayag, Gero, Paradise and Diamant, S19A](https://github.com/DenisSergeevitch/whales2human/blob/9fd51e07215717dc339d3bd649c5a0ab28373ac2/SOURCES.md#s19a-retagged-deployment),
[Gubnitsky et al., S04](https://github.com/DenisSergeevitch/whales2human/blob/9fd51e07215717dc339d3bd649c5a0ab28373ac2/SOURCES.md#s04-may-recordings),
[Jacobs, Gero, Malinka, Tønnesen, Beedholm, DeRuiter and Madsen, S06 v2](https://doi.org/10.17632/msvscjgtfp.2),
and the Dominica Sperm Whale Project. Respect the original source terms.
No input files bundled.
