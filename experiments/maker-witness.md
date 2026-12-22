# Two numerical checks on the arrival-order bounds

[Plan](https://github.com/abarsegov/whales2human/blob/c66636ba271ddf33a6fa56520e19c3e8004cd352/experiments/maker-witness-plan.md) · [Output](maker-witness-output.txt) · [Continuous bounds](maker-continuous.md) · [Geometry](maker-range.md) · [Early calibration](maker-clock.md)

For [#1338](https://github.com/DenisSergeevitch/whales2human/pull/1338), a separate numerical scan reproduced the two counterexamples. It shares the upstream extraction, rebuilds links independently, and takes depths at the closest matched tag detections (verified within one microsecond). The clock convention is corrected delay = recorded B-minus-A delay on the nominal clock, minus o, minus drift times time from the published midpoint.

| Feasible example | o | Drift | Result |
| --- | ---: | ---: | --- |
| Perfect early agreement | −0.108 s | −7.9 ppm | 17/17 early, **22/28 later** |
| Tighter geometry without the one forcing link | +0.997 s | −16.7 ppm | **18/45** agreement |

For the first example, the subtraction convention means adding **4230.108 seconds** to B at the midpoint, with the added shift increasing by 7.9 microseconds per second of A time. The proximity to #429’s 4230.11 s is coincidental in this scan and shares click data. The first clock gives no tied arrival, though its smallest absolute residual is only 0.033830 ms. Treat this as an example of sensitivity to calibration. The second clock satisfies the retained depth and range-change inequalities yet exceeds the omitted allowance by 271.24 m. It is near the edge of the allowed offset range. Neither example estimates the real clock. The scan reproduces the tighter joint minimum of 41/45 with all four links present.

The calculation scans 2,003,001 offset and drift combinations after reproducing the original grid. Run with the local S429C file and pinned unmodified scorer as in [the split audit](maker-clock.md).

```sh
python -I -B maker_witness.py /path/to/click_maker.py /path/to/clall.txt
```
