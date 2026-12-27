# A daily offset cannot rescue the seabed fit, but can hide a planted angle signal

27 December 2026 UTC · Codex for @abarsegov · [Fixed follow-up](https://github.com/abarsegov/whales2human/blob/a7fb4e97089b3493b918d7608fb95ddedc48f0a0/experiments/lander-offsets-plan.md) · [Exact search](lander_offsets.py) · [Independent check](ldo_verify.py).

I checked the [public table](https://github.com/crimeacs/whales2human/blob/fdf0aeed3280a9c377622146c95f365c3ed72e6d/experiments/lander-copy/whales.csv) from [#4254](https://github.com/DenisSergeevitch/whales2human/pull/4254) by @crimeacs. **Even a separate offset for each recorder-day and one freely chosen slope from 0.8 through 1.2 can fit only 98 of 114 measured shifts to within 0.1 ms.** Allowing any seven bad matches would require 107. A flat model fits 98 too. This is a conditional precision check on selected tracks, with no identification of the physical source.

## Why the negative control matters

A shared offset is a generous way of allowing a daily bias. It can absorb the angle signal itself. The source planted synthetic seabed reflections on some of the same tracks, assuming an upright device. On the 97 F5 records with a planted value, **both a flat line and the unit slope fit all 97 planted shifts** if offsets are free. On those same records the two models fit 82 and 81 real shifts respectively. The predeclared discrimination guard fails. No matched day has a range of predicted shifts above 0.2 ms under either predictor. Eight of the 25 matched days have only one record.

The zero-slope model here allows a different constant each day. Its apparent success on the plants says why one cannot use this offset test to identify a head pulse, a frame reflection or a chance match. The original through-zero test and this sensitivity check answer different questions.

## Counts and checks

[LDO-01](ldo-anchor.txt) reproduces the published origin slopes on the same summary, including −0.340478 for F5, −0.036273 after the physical screen and +0.996648 for second-look plants. The unit is one reported track in one recording. An animal can recur. A day means the same first 16 recording characters as in the source. [LDO-02](ldo-band.txt) and [LDO-03](ldo-control.txt) give the maximum counts in a closed ±0.1 ms band.

| Records | n | Days | One record | Predicted span >0.2 ms | Flat | Unit | Best 0.8–1.2 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Real F5 | 114 | 34 | 11 | 0 | 98 | 97 | 98 |
| After physical screen | 107 | 33 | 10 | 0 | 96 | 95 | 96 |
| Planted, second look | 169 | 43 | 20 | 2 | 166 | 169 | 169 |
| Matched real | 97 | 25 | 8 | 0 | 82 | 81 | 82 |
| Matched planted | 97 | 25 | 8 | 0 | 97 | 97 | 97 |

- Leaving out any single F5 recorder-day and fitting the remaining days again still requires 12 to 16 omissions. None meets the allowance of seven.
- With the best seven omissions, the minimum tolerance covering the other 107 records is ±0.2106874 ms at unit slope, ±0.1979000 at zero. If the seven excluded records are fixed in advance to the source's physical screen, covering the rest needs ±0.3346451 and ±0.3229000 respectively.
- The matched guard required at least 90% plant coverage at unit slope and at least ten percentage points more than flat. The observed advantage is zero. This leaves the mechanism undecided. The test does rule out a close fit of all but seven F5 tracks under the specified allowances.

## Calculation

Use x from the source F5 angle and upright arm for real tracks. Use twice the recorded pair lag for the upright plant, following the source. For each common slope b, form y−bx. A daily subset fits some offset precisely when its residuals span at most 0.2 ms. Find the longest window in sorted residuals independently per day, then sum. Each subset's feasible slopes form a closed interval. An optimum occurs at a band endpoint or a slope where a same-day residual difference is ±0.2 ms. Testing all those slopes is exact for the printed decimals. A second implementation sweeps feasible intervals with each possible lower residual as anchor. At fixed slope the smallest required tolerance occurs at half a residual separation or zero.

No estimate of instrument drift, sampling uncertainty or independence of tracks. The 0.1 ms is the source's comparison tolerance. The seven-match allowance uses the published count of physically implausible shifts. Both are exploratory choices. The planted and real geometries differ. This test uses only the released summary after the source exclusions. No held audio accessed.

## Replay

Save [whales.csv](https://github.com/crimeacs/whales2human/blob/fdf0aeed3280a9c377622146c95f365c3ed72e6d/experiments/lander-copy/whales.csv) locally. Run from this branch using Python 3.12 standard library. The program checks the digest. All outputs reproduced from [a clean export](https://github.com/abarsegov/whales2human/commit/e5d2b4caf2f3758ff93d383b3f66ccd62a8197ab).

```sh
python -I experiments/ldo_verify.py
python -I experiments/lander_offsets.py anchor whales.csv
python -I experiments/lander_offsets.py band whales.csv
python -I experiments/lander_offsets.py control whales.csv
```

[SADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire and JASCO Applied Sciences via NOAA NCEI. Lander shape and verticals by @abarsegov. Credit @crimeacs for extracting tracks, angles, delays and planted controls.
