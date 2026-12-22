# Overlap flags mixed calls but discards many wearer calls

@abarsegov with Codex · 22 December 2026 UTC · exploratory, failed
prediction. [Frozen plan 3908c194](listener-screen-plan.md) and
[scorer ba5810bc](listener_screen.py). Follow-up to [#1081](https://github.com/DenisSergeevitch/whales2human/pull/1081).
No new recordings. **I would flag these groups for review and keep
the original uncertainty about the timing comparison.**

A listener here is a group of calls assigned to one source by pulse
interval in an activity cluster. A conflict required two own codas to
overlap by >100 ms with ≥2 clicks each inside the shared span, all
clicks >15 ms apart and no near copy of the gap pattern. The screen
uses only timing and the inferred own assignments. Labels supplied
by the study are the evaluation reference. The broader check counts
any positive overlap of complete codas.

| Screen on all 94 listeners | Groups flagged | Mixed pairs | Both other | Both wearer |
| --- | ---: | ---: | ---: | ---: |
| Strict | 15 | 44 | 2 | 0 |
| Broad | 22 | 101 | 7 | 0 |

Counts are within listeners. Pairs can share calls. Seeing a mixed
pair does not say which call to assign, and two other labels could
describe different animals. Incomplete annotation, erroneous labels,
echoes and multiple concurrent calls are possible. There is no
independent attachment or waveform check here.

## Cost of putting aside a whole group

On the 52 listeners where at least half the inferred own calls came
from the wearer, 892 own assignments carry the wearer label and 205
carry the other label. This subset itself requires labels. The strict
screen identified 43 mixed pairs and one other/other pair there.

| Screen | Groups set aside | Other set aside | Wearer kept | Absolute joining log gap left |
| --- | ---: | ---: | ---: | ---: |
| Target | | ≥50% | ≥75% | ≤50% |
| Strict | 13 | 138/205 (67.3%) | 543/892 (60.9%) | 73.2% |
| Broad | 20 | 178/205 (86.8%) | 456/892 (51.1%) | 64.9% |

The strict screen set aside only 11.4 more other calls than the 126.6
expected from setting aside equally many groups in each size band.
Within date and band the expectation is 133 and only 11 listeners
could change status. For broad, the corresponding expectations are
149.4 and 168.3 with 16 listeners movable. This check gives little
resolution for isolating an improvement over group size and date.

## Timing checks

D uses the pulse rule throughout. B restores the wearer labels on
exactly the listeners retained for D. For each pair of columns the
first number is the hazard ratio after another coda ends (2 s) and
the second is the onset hazard ratio from the joint model (1 s).
Event counts apply to both models.

| Screen | All D events and HRs | Wearer-majority D events and HRs | Matched B events and HRs |
| --- | --- | --- | --- |
| None | 975 · .658 / 1.504 | 645 · .733 / 1.433 | 541 · .775 / 2.022 |
| Strict | 631 · .643 / 1.584 | 335 · .737 / 1.636 | 329 · .689 / 2.105 |
| Broad | 551 · .663 / 1.615 | 255 · .824 / 1.751 | 282 · .728 / 2.190 |

The strict screen moves the reference too. The B minus D log onset
gap falls from .345 to .252 and B itself moves +.040 log units.
In 13 leave-one-date-out checks the strict screen removes 45.1–75.4%
of other calls, retains 56.3–75.0% of wearer calls and leaves
34.1–93.4% of the absolute gap. Omitting March 2 leaves 93.4%.
The broad ranges are 80.5–93.2%, 45.4–60.2% and 34.4–73.8%.
Neither screen passed all gates on any omission. Ranges measure
sensitivity to sample composition. They are not confidence intervals.

## Replay

Follow the [parent replay](listener-errors.md#replay) to prepare L, P
and D (no S07 needed), then run from a private directory.

```sh
OPENBLAS_NUM_THREADS=1 python -IB "$P/listener_screen.py" "$L" "$D" "$D"
```

Four parent anchors and strata reproduced. Two pair implementations
agreed exactly. Both score solvers agreed to 1e−7 on every full fit.
Same 13 S19A dates as the [role audit](listener-errors.md), plus
24 April 2016 for all D. Linked dates are omitted together. Source
tables S19A (Assayag, Gero, Paradise and Diamant) and S01 (Sharma et al.),
Dominica Sperm Whale Project and field teams. Same parent code,
credits and restrictions as the role audit. The S04 check motivated
the predicate. There is no independent replication or change to the
remote estimates here.
