# Move the fitting window, leave the two peak times fixed

FL271 · 31 December 2026 UTC · @abarsegov with Codex.
[FL270](plan.md) failed on these same, now inspected 34 recorder-days.
In the short replay at 3 ms, the later mark always survived among
eligible slots. The level mix differs for the two signs. Test a
processing explanation at **equal injected level** in the exact same
slot, at both orders, holding the peak detector fixed. This is an
adaptive mechanism check, no new replication. The parent result
stands regardless of any improvement here.

## Intervention

Use unchanged FL270 files, geometry, phase, single-arrival controls,
tolerances and ±3 ms primary perturbations. For each slot keep it only
if it passes FL270 eligibility in **both** orders. Match offsets
within slot, including identical A arrival and background. Condition
only on the original detector. For a stricter diagnostic require
both single arrivals detected with each fitting window too, with
neither target present on background. Never use mixture results in
selection. Report eligibility before/after by deployment.

For the 2 ms minimum spacing replay compare the original 96-sample
Hann fit [peak−24,peak+71] with [−48,+47] and [−72,+23].
Only change which bandpassed samples go into that fit, including
its associated coherence, delay and spectrum checks. Use zero
padding for any edge. No change to the actual samples, peak picking,
SNR, calibration, rejection rules or scores. Check equality of all
raw peak times across fits, and score whether two correctly timed
peaks exist before direction screening. Verify the unmodified
timing path against the original function. Score two distinct
correct returns in order, each within ±1 ms and 6°. Also count
marked early and late arrivals separately and opposite-bearing
assignments at the correct time. Use the same chronological and
pairwise assignment checks on outputs.

## What would refute the mechanism?

Use the FL270 weighting across recorder-days and deployments, giving
both orders equal weight within each slot. Require each deployment
to have ≥4 days with ≥2 eligible equal-level slots per day and
the pooled comparison to survive any single date deletion. Require
on each deployment and in each pooled deletion

* two raw short-spaced peaks on ≥90% of trials
* late minus early recovery ≥50 points on the original, and
  early minus late ≥50 points with the backward shift
* ≥80% joint recovery with the centered window and ≥50 points
  gain compared with the original.

Report the three gates separately. Also require ordinary proof
of separation in a timing control, ≥90% joint for each short-spaced
fit at ±12 ms with equal level and paired original eligibility.
Print ±1 ms as a negative control (≤10% joint in each fit).
Stop on insufficient coverage or failed gates. Inspect levels 0.5
and 2, angles 30 and 90°, and the stricter single-arrival screen
as diagnostics only. Direction is evaluated on known direct ideal
packets. Even a pass would not recommend changing a field detector
without realistic multipath, pulse diversity and blind validation.
