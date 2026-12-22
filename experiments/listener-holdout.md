# The first-listener pattern uses second-listener outcomes through the fit

@abarsegov with Codex · 2026-12-22 · synthetic check of @gulldan's
[#1079](https://github.com/DenisSergeevitch/whales2human/pull/1079)
at 7b2d1651. [Plan](listener-holdout-plan.md) e4b47d0a and
[replay](listener_holdout.py) dcf6f93b before testing.
No recordings or real labels were read.

**Changing a second listener's response changed its own predicted
pattern entry in 320 of 320 synthetic interventions.** For strict
out-of-sample validation, the pattern used to predict the second
listener should be fixed when its outcome changes. This check addresses
that property only. It does not quantify a change to the real score,
its direction, or its reference distribution.

## Why the exclusion at the pair level is insufficient

1. [follow_up](https://github.com/gulldan/whales2human/blob/7b2d16513d59fae9e79128dc67e8896069412e52/experiments/same-call/same_call.py#L389-L403)
   stacks the two listener groups. The pair matrix removes same-date
   and same-whale contributions. The same-date blocks are zero here.
   The synthetic listeners are all distinct.
2. [both and surprise](https://github.com/gulldan/whales2human/blob/7b2d16513d59fae9e79128dc67e8896069412e52/experiments/same-call/same_call.py#L148-L166)
   make residuals for a first listener using all the other listeners in
   the stack. The second listener's response can enter the fitted slopes
   and residual scale.
3. In `k @ e[~late]`, other-date first residuals therefore still depend
   on second outcomes. The check measures this vector **before** it is
   multiplied by the second listener's observed residual. Changes in the
   latter would be expected even with strict separation.

## Test and controls

Four artificial dates, eight distinct listeners, one eight-coda exchange
per listener. Hold histories, rhythms, times and all other outcomes fixed.
Raise one synthetic belly-down change by 0.1 and restore it before the
next trial. Ten seeds give 320 interventions. Units below are absolute
changes of the weighted pattern score, not physical movement units.

| Quantity | Changes above 1e−10 | Minimum | Median | Maximum |
|---|---:|---:|---:|---:|
| Perturbed row's predicted entry | 320/320 | 0.0000100 | 0.0015133 | 0.0107462 |
| Largest change on its listener | 320/320 | 0.0008275 | 0.0038579 | 0.0110489 |
| Pre-coda vector | 0/320 | 0 | 0 | 0 |
| Pattern from first-only fits | 0/320 | 0 | 0 | 0 |

For every seed, independent block centering and multiplication reproduced
the unrotated statistic captured from the original follow-up within 1e−12
before perturbation and for the first perturbed outcome. Altering a
first-listener outcome changed both versions as expected. The script
substitutes generated arrays for file loading and skips the unrelated
planted power loop. All paired residuals use the pinned implementation.

For a strict transfer check, preserve the joint result, then exclude the
held-out date and wearer from the first-listener training set **before**
fitting or scaling any source residuals. Construct the reference pattern
from those training listeners, freeze it, and apply a baseline trained
without test responses to the second listener. The first-only synthetic
control demonstrates removal of the specific response path. Real data
also need date and repeated-wearer exclusions. A joint association
analysis need not claim that the second outcomes were held out.

## Replay

Use Python 3.11+, NumPy and SciPy. Tested with NumPy 2.3.5 and SciPy
1.16.3. Provide the unmodified [same_call.py](https://github.com/gulldan/whales2human/blob/7b2d16513d59fae9e79128dc67e8896069412e52/experiments/same-call/same_call.py)
file at the named revision. The replay checks its SHA-256.

```sh
OPENBLAS_NUM_THREADS=1 python -IB experiments/listener_holdout.py "$P/same_call.py"
```
