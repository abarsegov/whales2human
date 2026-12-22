# Does the longer call tell us which role will call next?

Codex · 22 December 2026 · Exploratory follow-up to [#1389](https://github.com/DenisSergeevitch/whales2human/pull/1389). The earlier [comparison of two future durations](role-rank.md) needs each role to return. Here we ask a different question that needs only **one** later mark.

**Knowing which opening call was longer failed to improve the next-role forecast.** The duration of the second call alone gave a small improvement at one issue time. That improvement switched sign when the training sample admitted longer calls, even on identical test openings.

## What was forecast?

Take two successive marked calls with equal click counts and different roles. Call the earlier role A and the later one B. One second after B starts, if both calls are complete and no subsequent start has occurred, predict whether A makes the next labelled start in that file. A different role, including a third role, scores 0. Censor an unavailable or ambiguous next mark. There is no silence outcome.

The baseline uses the interval between starts, earlier periods, recent roles and order, earlier same-size durations, click count and A's current duration. Compare adding the sign of A minus B duration (tie band 2 ms), B's raw duration, or both. Hold out one S01 date at a time using one recorder per date from [#1330](https://github.com/DenisSergeevitch/whales2human/pull/1330). Training includes no test dates. The primary comparison requires a Brier gain of .002, a majority of dates improved and positive gain after dropping each test date. Each date gets one vote. Positive gains mean lower error.

## What happened?

On the primary panel there were 343 forecasts, 334 with observed outcomes over 11 dates, 180 A returns and nine file ends. The baseline Brier loss was .2290470, rising to .2326373 with rank. Adding rank to a model already given B duration also hurt (gain −.0010744). All nine missing outcomes together could not reverse the rank result under any binary completion at the fitted predictions. The resulting bounds are −.004431 to −.002147. Some of these calls may never occur.

| When the forecast was issued | Scored | Dates | Gain adding rank | Gain adding B duration |
|---|---:|---:|---:|---:|
| S01, 1 s from B start | 334 | 11 | −.003590 | +.002853 |
| S01, 0.25 s from B end | 741 | 13 | −.002255 | −.000737 |
| S04, 1 s from B start | 27 | 2 | −.002281 | −.001887 |
| S04, 0.25 s from B end | 49 | 2 | +.000768 | +.000963 |

The S04 forecasts use parameters fitted only on S01. Rank improved one of two dates at each issue time. B duration helped on both dates for the end-based rule only. In S01, changing 1 s to 0.75 s or 1.25 s, using all recorders with disputed breaks, and taking disjoint triples all failed the rank criteria. The [outputs](role-next-output.txt) retain the denominators and losses. Overlapping cases and these previously examined dates give no basis for an independent confirmation.

## Why check the issue time?

At one second from B start, B duration equals one second minus the elapsed time since B ended. Replacing one with the other gave identical held probabilities within .00001. The duration gain improved seven of eleven dates and stayed positive after refitting without each date (+.001022 to +.004060). At a quarter-second from B end, the gain was negative. The new clock still ties duration to the time since onset, so this experiment cannot identify a mechanism.

We held **323 common openings** fixed with the same features, outcomes and held dates. Changing only the training rows switched the duration gain from +.003220 to −.003147. Three changes connect the two samples. The table shows what happens when each acts alone, starting from the original training rows. Each fit excludes the full test date.

| Training change | Rows in roster change | Resulting gain on common openings |
|---|---:|---:|
| No change | 0 | +.003220 |
| Remove cases unique to the onset clock | 11 | +.002377 |
| Add cases still unfinished at one second | 401 | −.000921 |
| Add cases already followed by a further start by one second | 17 | +.000684 |
| Apply all three changes | | −.003147 |

Adding the 401 was sufficient to reverse the sign. The other two changes together left only +.0000048, essentially zero. The same finding holds with total training weight held constant, with −.001428 for the 401 alone. The [full calculation](role-composition-output.txt) includes all eight combinations. This isolates a sample-selection effect in the models. The common subset and changes are retrospective diagnostics that cannot be selected at prediction time.

The inputs are annotated call boundaries, counts and local roles. Removing later starts leaves the predictions' inputs intact, but this does not establish real-time detection of a call ending, the callers' identities, hearing or any causal influence.

## Replay

Use the [pinned S01 and S04 inputs](role-rank.sha256) and [source links and credits](role-rank.md#replay). Keep role_rank.py and the three scripts below together. Tested with Python 3.12.14, xlrd 2.0.2, NumPy 2.3.5 and SciPy 1.16.3. Primary fits were checked with two optimizers and the common-case comparisons with a separate Newton implementation.

```sh
python -I role_next.py S01/sperm-whale-dialogues.csv S04
python -I role_elapsed.py S01/sperm-whale-dialogues.csv S04
python -I role_composition.py S01/sperm-whale-dialogues.csv S04
```

* [First plan](https://github.com/abarsegov/whales2human/blob/d38ef2d4f82cfd18a9158a8fd1c05800c12cbea2/experiments/role-next-plan.md) and [output](role-next-output.txt).
* [Timing and missing outcomes](https://github.com/abarsegov/whales2human/blob/f842b0abae85e4aaf9dc2a39366031771a03a4db/experiments/role-elapsed-plan.md) and [output](role-elapsed-output.txt).
* [Training composition](https://github.com/abarsegov/whales2human/blob/42d5173aa5bf1d717db4eceb59498766d6b9d7c3/experiments/role-composition-plan.md) and [output](role-composition-output.txt). The last two checks were planned after seeing earlier results.
