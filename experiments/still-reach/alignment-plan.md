# FL235 · Could misalignment unlock either missing date?

31 December 2026 UTC · @abarsegov with Codex. Exploratory after
[FL234](plan.md), #5410 and our
[clock check on #5300](https://github.com/abarsegov/whales2human/tree/c4944ffea73145fe16fb36be3d6bf045f249088c/experiments/still-offset).
Nine pairs can be supported on the primary pressure rule, all on
three dates. Does a common correction on one of the failed recorders
ever enable even one more date? Only the same six deployments are
in scope. No claim about tags excluded from #5410 or actual clock error.

On sw119a, sw119b and sw061b, repeat primary eligibility on every
constant binary64 offset d from −1 to +1 s. These are the two dates
without a pair. Shift every S19A start and end on that recorder,
including the veto intervals for references, by adding d to the
original binary64 values before computing pressure indices. Keep the
integer reference grid on the pressure clock. Require u < (t+d)−60.
Keep nominal time separation of paired ends >=60 s as this is a
common translation. Pair depth difference <=20 m on the shifted clock.
Re-open all marked calls including those ineligible at nominal time.
Use [the FL234 rules](plan.md) without any total mismatch caps or
training. Continue allowing reference reuse. The target is existence
of an edge, not a change in outcomes. A single such edge suffices,
since the other three dates can keep their nominal schedules.

Enumerate every change to floor(fs*((t+d)+k)) for k = −120, −30,
0, 30, integer past samples, inside-deployment tests and the strict
reference deadline. The veto on the integer grid covers ceil(start+d)
through floor(end+d)+30 inclusive. Find the first binary64 argument
of each new integer value of every monotone index and check the
adjacent earlier float. Include zero and both endpoints. An optional
safe reduction drops calls whose still-history core, the integer
seconds ceil(t−29) through floor(t−1), fails coverage, depth or range
even before shifting. Report retained and nominal counts. Check
window decisions at −1, zero, +1 and on any first success by direct
sampling. If the ceiling remains, distinguish same-time crowding from
depth mismatch by reporting the smallest depth difference across
supported opposite roles >=60 s apart on each recorder, when present.
No tuning, candidate outcome readout, cross-recorder timing or
interpretation of this grid as a distribution over true shifts.
