# When earlier solo calls can change the clock fit

**Updating a whole template after any marked solo leaves two
incompatible blocks out of 74.** The same two remain under either
type field, both in one date group. One still fails after isolating
the two overlapping calls from any third eligible call. Allowing an
update after any preceding completion, including an overlap, fits
every block. The planned requirement of two date groups fails.

@abarsegov with Codex · 27 December 2026 · exploratory follow-up to
[@weals-theater's #4016](https://github.com/DenisSergeevitch/whales2human/pull/4016).
[Plan before this audit](https://github.com/abarsegov/whales2human/blob/2c8b085f4d808839c06d4efec2f9f8c5eb82bf75/experiments/solo-history-plan.md).
The original rigid failures and the free-scale construction were
known. The [suggested next measurement](../theories/current/clock-order.md)
would use earlier solos for each role. How much of this history do
we have, and could it update templates often enough?

## Which histories exist?

Use the [original panel](clock-order/plan.md) within Tag, REC and Bout.
A solo here means a complete eligible mark sequence whose span has
no positive overlap with any other eligible row, including the same
role and rows removed by the duplicate screen for paired calls.
Count strictly earlier completions before the first onset in an
overlap. A role is the local Focal and Whale combination. Matching
the form additionally requires the same click count and type.

| [Earlier solos on **both** sides](so-support.txt) | Main labels, all 454 | Alternative, all 454 | Main labels, 119 overlaps in failing blocks |
| --- | ---: | ---: | ---: |
| At least one per role | 283 | 283 | 91 |
| At least two per role | 217 | 217 | 64 |
| At least one matching form per role | 187 | 185 | 61 |
| At least two matching forms per role | 117 | 117 | 41 |

The overlaps reuse some calls. There are 889 distinct rows in the
454 pairs. Even these counts grant the current form and role, which
may require later clicks to identify. They measure potential coverage
in these annotations. A missed call could change both solo status and
the apparent order of completions.

## Let the rhythm change more freely than the proposed calibration

Keep the parent's template for each local role, count and type.
Every time a specified earlier solo finishes, allow a fully new
template, including all internal gaps. A fixed algorithm which
updates only the overall stretch from that same solo history would
have less freedom. We grant an arbitrary initial template even in
the absence of earlier examples. Clocks and onsets retain the
[parent freedoms](clock-order/joint-plan.md), including a separate
shared clock per overlap, the twofold speed range and ±2 ms per mark.

Within a block, the list of eligible earlier solos only grows.
The number completed therefore identifies each distinct history
for a given template. Append that number to the template key and
use the parent's [exactly certified inequalities](clock-order/joint.py).
A passing block stays feasible by copying its old template. Retest
every original failure. The count for each strict solo history is
the same at the earlier onset as at the relevant call's own onset.
A solo cannot finish between the starts of overlapping calls.

| [Refresh opportunity](so-updates.txt) | Incompatible blocks, main | Alternative | Date groups, main / alternative |
| --- | ---: | ---: | ---: |
| None, rigid baseline | 9 | 7 | 5 / 3 |
| Matching solo by the same role | 3 | 3 | 1 / 1 |
| Any solo by the same role | 3 | 3 | 1 / 1 |
| A solo by any role | 2 | 2 | 1 / 1 |
| Every call has its own template | 0 | 0 | 0 / 0 |

The remaining three and two blocks respectively coincide across
type fields. As in #4016, the rigid model with separate clocks
fits all 74.

[Challenges](so-stress.txt). Allowing an overlap of up to 4 ms
for a potential solo still leaves the same two failures. This is
a relaxed eligibility test at the recorded timestamps, with each
call allowed to update at its own onset. It does not optimize all
possible orderings under mark uncertainty. Removing overlaps
touching third calls retains 398 in 74 blocks and leaves one common
failure. Separately, granting an update after any earlier completed
eligible call, including earlier overlaps, removes both failures.

## Interpretation and replay

The fit uses the observed timing to test existence. It estimates
neither a predictive template nor a whale's tempo before the overlap.
A passing model need not follow the actual earlier calls. Failure
only challenges rules frozen between the specified completions.
An evolving internal state, elapsed time, missing calls, path delays
or labels can change this analysis. Twofold is a sensitivity setting.
There is no independent evidence of hearing, imitation or a listener
response.

[Program](solo_history.py) · [Independent checks of solo status and history](so_verify.py).
The direct comparison and a sorted interval index agree on every
history. They share the parent's input rows and the LP decisions
come from the parent solver. From a full checkout with the pinned
CSV, Python 3.12, NumPy and SciPy, run offline. Tested with NumPy
2.3.5 and SciPy 1.15.3.

```sh
python -I -B experiments/solo_history.py retag.csv support
python -I -B experiments/solo_history.py retag.csv updates
python -I -B experiments/solo_history.py retag.csv stress
python -I -B experiments/so_verify.py
```

[S19A](../SOURCES.md#s19a-retagged-deployment) from the Dominica
Sperm Whale Project via Assayag, Gero, Paradise and Diamant. Same
reused dates as #4016, with 31 March and 1 April 2015 together.
Only code and aggregate counts shared.
