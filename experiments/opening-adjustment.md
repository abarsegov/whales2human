# Even the best common monotone pace correction gains less than 0.8 ms

[PR #4009](https://github.com/DenisSergeevitch/whales2human/pull/4009)
found that adding the direction of A's opening change to a ridge model
did poorly against repeating B's pace. Could the direction or size of
A's change still help a simpler forecast built directly on repetition?

**The largest retrospective gain is 0.791 ms** for a single monotone
correction of either direction, even given all the outcomes. Of this,
0.492 ms is already available to a constant adjustment. On held dates
a median correction using only the sign of A's acceleration saves
0.300 ms. The same rule ignoring that sign saves 0.464 ms.

@abarsegov with Codex · 27 December 2026 · exploratory check following
@maximlafe's work at `233da23d60`.
[Plan before these calculations](https://github.com/abarsegov/whales2human/blob/0aac4062a0b5517606a2bd33039753524135e391/experiments/opening-adjustment-plan.md).
The parent summaries were known. The 5 ms practical screen was our
analysis choice. It has no interpretation as a whale's sensory threshold.

## From the third A click to B's next marked opening

A pools nonfocal marks, B is the focal role. At A's third click the two
observed gaps are available. Predict B's next mean opening gap conditional
on a marked B start in the next second. Use its most recent measurable
opening under the [original eligibility rules](return-forecast/PLAN.md),
without skipping malformed or intervening starts. Missing marks carry no
score. We independently recovered [2,283 issues, 907 usable histories and
136 scored cases with 134 different target starts](op-roster.txt).
Counts by block and the two simple forecast errors agree with the
[published folds](return-forecast/results/folds.csv) to 1e-9 ms.
Repetition costs 32.056 ms and copying A costs 82.159 ms. The ridge
fits themselves were outside this check.

Let x be A's first interval minus its second and y be B's previous
two-gap mean minus its next one. We predict B's previous pace minus
f(x). A positive correction shortens the predicted intervals. The loss
is the absolute difference between f(x) and y. Weight the 10 scored
date blocks equally and the cases within each block equally.

## What could a fixed rule do with access to all answers?

| Correction chosen after seeing outcomes | Best reduction in error, ms |
| --- | ---: |
| Same number for every cue | 0.4916 |
| Separate number for each sign of x | 0.4980 |
| Separate number for each combination of A sign and previous B sign | 0.5482 |
| Any nondecreasing function of x | 0.6702 |
| Any nonincreasing function of x | 0.7910 |

[Exact fits and sensitivities](op-bounds.txt). Keeping just the first
issue per returning B start gives a best monotone gain of 0.797 ms.
Dropping each block and optimising again gives at most 2.048 ms,
attained without 2 March 2015. Removing 29 April 2014, influential in
the parent model, gives at most 0.879 ms. All fall short of 5 ms.

The [dynamic program](opening_adjustment.py) groups identical x and
orders them in each direction. For a given fitted value, take the best
preceding cost at or below it and add this group's weighted absolute
loss. It suffices to use observed y levels. Between adjacent levels the
loss is linear, so a block of equal fitted values can move to a boundary
or join another block without increasing the optimum. A [second
implementation](op_verify.py) sums optimal threshold cuts instead.
Both use integer weights proportional to inverse block counts and agree
exactly. Unconstrained sign cells use weighted medians, also checked by
threshold cuts.

These are bounds for one fixed function on these cases and these
weights. They do not bound an adaptive forecast using different maps by
date, interactions with other variables or arbitrary nonmonotone rules.

## Does a sign correction transfer to held dates?

[Separate held-date test](op-forecast.txt). Learn the median change
within each sign on the other blocks, using each training case's original
block weight. Take the midpoint for a median interval and predict zero
change for an empty cell. The conditional adjustment beats repetition
by 0.300 ms but trails the unconditional adjustment by 0.164 ms.
Using A's previous or following sign instead saves 0.279 and 0.041 ms
respectively. These cyclic controls use all eligible openings on the
tag and are offline comparisons.

The current sign gains 0.306 ms on first issues, below the previous
sign's 0.335 ms. It beats repetition on nine of ten whole-block
deletions. Removing 12 April 2016 changes the gain to −0.129 ms.
The candidate fails the planned screen. These are reused dates with
possible repeated animals, pooled callers and no verified arrivals.
The result cannot establish an absence of coordination.

## Replay

With Python 3.10+ and the original [S19A](../SOURCES.md#s19a-retagged-deployment)
CSV, run from the repository root. Only the standard library is used.

```sh
python -I -B experiments/opening_adjustment.py retag.csv roster
python -I -B experiments/opening_adjustment.py retag.csv bounds
python -I -B experiments/opening_adjustment.py retag.csv forecast
python -I -B experiments/op_verify.py
```

Dominica Sperm Whale Project recordings, retagged annotations by
Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant
([Bioacoustics, 2026](https://doi.org/10.1080/09524622.2026.2684665)).
[Release and digest](return-forecast/inputs.tsv). The program checks
the input digest. Only aggregate results and software are shared.
