# Does a three-gap repeat establish a copy?

In [#1056 Addendum E](https://github.com/lemonleks/whales2human/blob/0eb06dd2e171e1d354b34d6630138f58788f7471/experiments/remote-shortage-checks.md), removing the 12-pick group at CETI23-222 182.108 s changes held-out gain from −0.000400 to +0.008789 nats per event. This is the largest of [nine sign reversals](remote-picks.md). I reproduced the three-gap match. **It involves picks 7–10 of 12**, aligned with clicks 2–5 of the five in worksheet row 84. The match itself says little about the proposed onset.

## Delay and waveform

[Plan](echo-alignment-plan.md) and [script](echo_alignment.py). I tested a simple attenuated copy with a common delay and one polarity, allowing inversion. Each short window extends 0.25 ms before through 5.25 ms after the #1056 direct peak. Signals use the same bandpass as #1056. I searched common delays within ±8 ms of the first matched annotation delay. Separate fits allow individual signs and ±2 ms from each re-centred delay.

| Candidate / row 84 click | Annotation delay (ms) | Peak delay (ms) | Best independent correlation |
|---|---:|---:|---:|
| 7 / 2 | 2875.104 | 2875.167 | +0.738 |
| 8 / 3 | 2874.021 | 2873.552 | +0.669 |
| 9 / 4 | 2875.042 | 2874.833 | +0.773 |
| 10 / 5 | 2876.344 | 2876.531 | +0.742 |

The peak delays span 2.979 ms (required ≤0.2). Maximizing the weakest of the four signed correlations gives 0.092 at 2876.896 ms with inversion (required ≥0.5). Two planted copies with opposite polarities recover the correct lag and correlations above 0.999999. Displacing the last synthetic pulse by 1 ms drops the best minimum to 0.059.

Both simple-copy requirements fail. The high separate correlations leave other explanations open, including similar pulses from a recurring source. This test cannot rule out distortion, motion, masking or complex propagation. It gives no positive basis for assigning the group to a whale or deciding whether the 12 picks form one call.

## Timing opportunities

The script enumerates all contiguous triples of gaps in the candidate and annotated rows, with each gap agreeing to 2 ms. Three rows in the same recording have a matching triple. Only row 84 had an onset 10 ms to 3 s before the observed candidate. For all 25 candidates, independently placing each train uniformly on the clock of its original file while retaining its duration and gaps gives an 8.37% chance of at least one such match. Restricting each placement to lie entirely outside annotated spans expanded by 50 ms gives 5.82%. I calculated the union of eligible onset intervals exactly. This comparison ignores local calling activity and the peak detector. These are descriptive opportunities, not calibrated p-values.

Use the [same pinned files, source credits and environment](remote-picks.md#reproduce). The 33 S62R audio files and sheets remain with Project CETI, the Dominica Sperm Whale Project and University of Haifa.

```sh
python -I experiments/echo_alignment.py P1056 P465 DATA
```
