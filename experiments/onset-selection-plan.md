# Does the onset alarm retain unusually predictive calls?

22 December 2026 UTC · @abarsegov with Codex · 9385d18b.
Exploratory attribution after seeing [opposite gains](acoustic-return.md)
from anonymous alerts matching nonfocal beginnings. A sparse alarm may
look useful if it selects marks that tend to precede wearer starts
even within the same recording. Is this pattern consistent across dates?

## What stays fixed

Keep the [11 clips and conditional return sets](acoustic-return-plan.md)
and both independently scored dates. Same S04 source, role, exclusion,
clock, causal limits and private view inventories. Take **all** nonfocal
first marks in these clips, including weak ones. Include a mark if at
least one 200 ms decision at age [200,800) ms is in a set with both
hits and misses. A marker with no such decision cannot improve that
conditional forecast. Count excluded marks. Eligibility and outcomes
are used for this retrospective calculation only.

With the same annotation clock throughout, record whether the sound
raised an any-start alarm within 5 ms. The primary alarm is fixed by
[the other date](blind-start-plan.md), available at least 165 ms
before issue. Keep actual labels and ages even for undetected marks.
Repeat at the other grid and with [the product alarm](separate-onset-plan.md),
which failed its coverage target. This is a selection diagnostic,
not another attempt to pass the forecast.

## Comparison

For every eligible nonfocal mark sum hits minus expected hits over
its eligible steps. The probability of each hit given the number in
its set is proportional to its base weight times the elementary
symmetric sum of order one lower on the remaining rows. Normalize
by the symmetric sum on the full set. Check sums against hit counts
and the derivative of the conditional likelihood. Overlapping marks
can receive the same step. Report this and repeat dropping all
marks sharing a step. The sum is the local effect of increasing log
weight per retained mark, distinct from a capped 1.5 forecast.

Compare the retained sum against the average for exactly the same
number of eligible marks per clip chosen uniformly. Show fixed-count
expectation, spread, the upper fraction from 50,000 such selections
(NumPy default_rng seed 938518), and the smallest retained-minus-
expected sum deleting one clip. Preserve each mark's whole history.
Also compare within clip and (a) number of eligible decisions,
(b) presence of any scanner peak within 5 ms, (c) above/below the
clip median absolute peak first difference in ±5 ms around eligible
marks (equal goes low). Report how many marks can exchange in each
comparison. An artificial thinning benchmark cannot test random
assignment of natural signals.

Expect positive excess above the 95th percentile on each date, still
positive after every single-clip deletion, additional stratification
and removing shared steps, on both grids for the any-start alarm.
Failure on either date rejects this consistent selection account.
No inference from the product sensitivity can reverse that decision.
Use no posterior measurements in the detector. No movement, alternate
direct path or source verification here.
