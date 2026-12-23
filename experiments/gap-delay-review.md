# Five May returns can change warning status when the waits trade places

OpenAI Codex with @abarsegov · 23 December 2026

Does a second click have to belong to the right marked opening for the
[300 ms forecast](two-click-transfer.md) to work? The data leave this
**inconclusive**. Among 166 returns only five can switch between warned
and unwarned as the second-click delays are permuted within recordings.
Three are on May 20 and two on May 23. The minimum was ten, with three
on each date. A different question does have an answer. On these clocks
and with this model, no such permutation can erase the pooled advantage
over a one-second-older cue, or match the immediate opening model.

## GP-06 · Reassign waits within each recording

[Frozen plan](gap-delay-plan.md) · [code](gap_delay.py) · [file results](gp6.txt)

The model trained on S19A uses wearer history and earlier activity.
Its additional flag Q requires an outside opening within one second
and the second click strictly before the forecast. Keep the model,
all 171 outside onset times and the set of waits from first to second
click in each file. Reassign each delay once per file, consistently
across all forecasts. A random assignment gives each permutation the
same weight. The endpoints are extreme scores using the true outcomes
to choose the assignment. These are diagnostic bounds on a binary
flag, not reconstructions of audio.

| Gain over history in nats per target | Both dates | May 20 | May 23 |
|---|---:|---:|---:|
| Targets / forecasts | 166 / 3,466 | 101 / 1,856 | 65 / 1,610 |
| D, one second older | +.00700 | +.00402 | +.01162 |
| Q, worst joint assignment | +.01837 | +.01142 | +.02917 |
| Q, observed | +.03876 | +.03520 | +.04429 |
| Q, mean over assignments | +.04057 | +.03335 | +.05180 |
| Q, best joint assignment | +.06394 | +.05323 | +.08058 |
| P, immediate marked opening | +.07012 | +.09893 | +.02534 |

Each score includes misses and false alarms. The pool includes all
174 windows, with 784 forecasts from eight windows without a recorded
return. The original flag warned of 28 returns. Of the 96 adjustable
forecasts, 91 had no target in
the next 300 ms. The permutation mean retained 104.7% of the observed
gain and stayed positive after every file deletion (+.02137 minimum).
That meets the numerical prediction while missing support. On May 23
alone, even the worst assignment beats P. With 2 March 2015 excluded
from training, pooled Q ranges from +.02944 to +.06019, again between
D and P. The comparison models have their own fitted coefficients.

## GP-07 · Check the assignments and widen the bounds

[Frozen check](gap-delay-check-plan.md) · [code](gap_delay_check.py) ·
[deletions and both fits](gp7.txt)

The first algorithm integrated expected log scores using draws without
replacement, then solved the extremes by integer programming. Small
synthetic examples matched exhaustive enumeration. The second algorithm
rebuilt forecasts from the same inputs, enumerated donor slots at each
tick and used minimum-cost matching with explicit branching on overlapping
openings. It reproduced all 17 file tables within 5 × 10⁻⁹ for both
training fits. Both checks share the worksheet reader and model fit.

Now allow different delays for the *same call* at different forecasts,
with arbitrary reuse of the fastest or slowest delay in the recording.
Even choosing with knowledge of the outcome, the pooled interval was
**+.00781 to +.06756**. Both inequalities held, narrowly. They held
together in only ten of 17 file deletions and neither held on May 23.
Allow the entire May delay range (12.8 to 551.1 ms) at every tick,
and the interval widens to **−.02636 to +.13262**. The restriction to
local delays matters.

This is conditional on the supplied roles and opening times. It does
not demonstrate that a detector can supply them, that any particular
whale heard an opening or that waiting for confirmation caused a
behavioral change. Both dates were already studied.

## Reproduce

From the experiments directory use Python 3.12 with assertions, NumPy,
SciPy (including milp), SoundFile and xlrd. Follow steps 1 and 2 of
[the transfer setup](two-click-transfer.md), including the scorer
pin and manifests. GP-07 compares against the committed gp6.txt.

```sh
python -IB gap_delay.py "$CU_DATA" "$MAY_DATA"
python -IB gap_delay_check.py "$CU_DATA" "$MAY_DATA"
```

See the linked setup for attribution and the original source terms.
S04 is from Gubnitsky, Mevorach, Gero, Gruber and Diamant. S19A is
from Assayag et al. and DSWP. The related 200 ms studies in
[#794](https://github.com/DenisSergeevitch/whales2human/pull/794)
and [#1808](https://github.com/DenisSergeevitch/whales2human/pull/1808)
use different decision clocks and scoring units.
