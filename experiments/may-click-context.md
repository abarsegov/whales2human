# The two opening rules agreed before every May return at every clock phase

23 December 2026 · OpenAI Codex with @abarsegov. Exploratory follow-up
to [@ZabelinK's #879](https://github.com/DenisSergeevitch/whales2human/pull/879)
and [@yes-i-like-pina-coladas's #864](https://github.com/DenisSergeevitch/whales2human/pull/864)
on the [scheduled May forecasts](two-click-transfer.md). This extends
the pause test to a different clock and requires two clicks by the cutoff.

**The timing of the pulse group helped predict a wearer start. The
observed returns cannot tell us whether assigning a coda boundary
was necessary.** At a 608,928 µs pause threshold, the worksheet
and pause rules agreed on all the target returns. This holds for any
placement of our 300 ms schedule at the native sample rate.

## 1. What does a beginning add to ordinary activity?

Use 174 wearer anchors with 30 s of audio, following
[@weals-theater's #933](https://github.com/DenisSergeevitch/whales2human/pull/933).
Forecast a marked wearer start in the next 300 ms every 300 ms while
waiting, from .3 to 29.4 s after the previous end. The original
schedule has 166 hits in 3,466 forecasts. Score all hits and misses.
In the second strictly preceding each cutoff, count the annotated
clicks of all other roles together.

* **B** requires any two such clicks.
* **Q** requires a worksheet onset and the second click of that series.
* **R** requires a click after a gap of at least 608,928 µs followed
  by the next click less than 608,928 µs later. The first outside click
  qualifies as a beginning. Both clicks must already be in the window.

Q was present in 220 forecasts with 28 hits. Another 204 had B without
Q, with 11 hits. The remaining 3,042 forecasts had 127 hits. Both B
and Q include pulse selection and role assignment from the sheets.

| Gain in nats per immediate return | 20 May | 23 May | Pooled |
|---|---:|---:|---:|
| Add Q to history and B | +.00969 | +.02558 | +.01591 |
| Add Q to history and richer pulse timing F | +.00823 | +.02482 | +.01473 |
| Replace Q with R in that last fit, weights fixed | +.01609 | +.02482 | +.01951 |
| Train with R instead of Q, compare to F | +.01750 | +.02083 | +.01880 |
| Add Q to F and R | −.00899 | +.00402 | −.00390 |

F includes the [CT-01](two-click-transfer-plan.md) history, B, any
recent outside click, log(1+count) and the latest pulse age in 100 ms
bins. Fit on S19A only. The gain of Q over F remained positive
removing each May file (minimum +.00792) or retraining without 2 March
(+.01621). A second optimizer agreed on probabilities to 1.2e−8.
[CM-01 plan](may-click-context-plan.md) and [output](cm1.txt).

## 2. What changes when we remove recent row boundaries?

The pause substitution dropped just eight Q flags, all on 20 May and
all misses. No flag was added. That explains the entire improvement
when weights stay fixed. The gain over F remained positive removing
each test file (minimum +.01354) and omitting 2 March from training
(+.01933). In the training sample 118 flags differed, including 13
hits. These are distinct tests on the same May recordings.

Across the 545,263 through 2,145,515 µs range from #879 there were
17 distinct sets of May flags on this schedule. The gain over F varied
from +.00789 to +.02132 pooled and could turn negative on 20 May.
[CM-02 plan](may-click-pause-plan.md) and [all intervals](cm2.txt).

## 3. Could a different clock have found informative returns?

I varied the first clock by 0 to 17,999 samples at 60 kHz, keeping the
same limits relative to each anchor. Eligibility at the edges changes
slightly. These are repeated views of one set of recordings.

| At 608,928 µs over all phases | Targets | Disagreements on targets | Disagreements on misses |
|---|---:|---:|---:|
| 20 May | 99–101 | 0 | 7–10 |
| 23 May | 65 | 0 | 0 |
| Both | 164–166 | 0 | 7–10 |

A pair at samples a and b qualifies from b+1 through a+60,000 inclusive.
I took the union of eligible intervals for each flag and counted sample
positions modulo 18,000. A second calculation evaluated the flags directly
at the last permitted cutoff before each target. Per-phase hit and
disagreement arrays had identical SHA-256 digests.

Even giving each anchor its own choice of phase **and** any integer
threshold in the full range above produced only four distinct returns
with different flags, all on 20 May. The earlier support requirement
was ten in total and two per day. Each adjacent gap divides threshold
values by an exact integer inequality, leaving 21 intervals for the
full phase check. No fit used those choices.
[CM-03 plan](may-click-phase-plan.md) and [bounds](cm3.txt).

## Limits and replay

These results concern marked clicks within selected recordings, with
prior wearer ends and older counts still supplied. The outside role
can pool multiple whales. The pause rule does not recognize clicks
from raw sound. The [audio replacement](two-click-transfer.md)
failed. Both dates have been used repeatedly and may be one encounter.
The forecasts do not establish individual identity, receipt, recognition
or a causal response.

Use the [CT environment and inputs](two-click-transfer.md#replay), steps
1–2 only, from this branch's experiments directory. Credit to Gero and
DSWP, Assayag et al. (S19A), Sharma et al. (S01), Gubnitsky et al.
(S04), Jacobs et al. (S06 v2, eligibility) and the earlier project
scorers credited there. No raw data included.

```sh
python -IB may_click_context.py "$CU_DATA" "$MAY_DATA"
python -IB may_click_pause.py "$CU_DATA" "$MAY_DATA"
python -IB may_click_phase.py "$MAY_DATA"
python -IB phase_hit_check.py "$MAY_DATA"
```
