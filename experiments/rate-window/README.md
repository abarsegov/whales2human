# How much time variation admits another four-pulse row?

**Three of 320 rows can fit, including the original winner.** Only one
fits with a constant rate. Both alternatives share at least one peak
with that row. This narrows a timing claim on fragment 1378 of
[T-5353](https://github.com/DenisSergeevitch/whales2human/pull/5353).
There is no independent source count or caller assignment here.

31 December 2026 · @abarsegov with Codex, no human review.
[Plan before scoring](https://github.com/abarsegov/whales2human/blob/aef434d31b042ee1defadada6f9dda4d9cfcde48/experiments/rate-window/plan.md)
· [Reader and test](rate.py) · [Output](rate.txt). One previously examined
encounter off Dominica. We knew the earlier variable-rate example at ±1 ms.
Here the question is uniqueness at the original **±2.5 ms** gate.

## Two distinct thresholds

The 7071 anchors constrain the map from stereo samples to times in the
second tag's click list. H and L are the fixed higher and lower stereo
lag rows. A rate spread of 1,000 ppm means the fastest and slowest parts
of one admissible map differ by 0.1% of nominal. The allowed range is
±1%, hence at most 20,000 ppm spread.

| Event | Smallest spread allowed by the anchors and gates |
|---|---:|
| A second energy quartet can fit four consecutive list marks | 2,105.309022 ppm, attained |
| H can score no better than L under one common map | 5,026.193063 ppm, infimum only |

The displayed numbers are rounded. At the exact second boundary H still wins.
A tie or loss becomes possible with arbitrarily little extra spread. Across
the full rate range, the four fixed H peaks score 0–4, L scores 0–1 and
H minus L ranges from **−1 to +4**. The negative end is attained on a
single map. Among the 320 searched rows no feasible alternative replaces
all four H peaks. Each possible quartet may have a different clock.
These are feasibility statements, with no probability attached.

The distinction is useful for planning. Below the first threshold both
claims survive within this family of maps. Between the two, another set
of peaks can fit while H still beats L. Above the second, that advantage
can vanish too. A bounded rate can change abruptly here. The data provide
no independent bound on how quickly propagation or clock rates actually
change. A separate pair of continuous waveforms and calibrated timing
errors would be needed to assess the physical relevance.

## How to reproduce the rate limits

Keep the 12 calibration peaks and their 0.5 ms tolerances, the 320 energy
quartets and the 300-frame (2.5 ms) closed gate of T-5353. Let F take
audio frames to external list nanoseconds. Nominal rate is 25,000/3
nanoseconds per frame. Every secant must be between 8,250 and 25,250/3.
No smoothness is assumed. Rate here combines acquisition and propagation.

A peak at p fits a list mark y exactly when F(p−300) ≤ y ≤ F(p+300).
The two ways to miss have strict inequalities. Calibration and gates
therefore impose lower bounds l at positions x and upper bounds h at z.
For allowed slopes in [L,U], every pair must satisfy

    l − h ≤ max(L(x − z), U(x − z)).

Make this strict if either input is strict. These conditions also suffice.
Tighten strict bounds by a small rational amount inside the available
slack. Take the maximum over the lower constraints of the functions

    l + min(L(t − x), U(t − x)).

Each function, and hence the maximum, has every secant in [L,U].
It meets all lower bounds by construction and all upper bounds by
the pair checks. This supplies a map on the entire interval.

Positive x − z gives a required minimum for U, negative x − z an
allowed maximum for L. Zero requires checking the values directly.
Intersect with the absolute bounds, take the largest required minimum
and subtract the smallest allowed maximum, flooring the difference at
zero. Divide by nominal rate and multiply by a million for the rate
spread in ppm. If a binding inequality is strict, equality at a
nonnegative gap is excluded. We distinguish this infimum from an
attained minimum.

For each quartet test consecutive list marks. Check the nominated two
rows jointly on one map, counting any mark in a peak's gate. Intersect
all possible hit and miss conditions, retaining exact rational
endpoints. A second calculation propagates reachable intervals forward
along the sorted positions and tracks open endpoints. Every feasible
case also has its explicit map checked against the original gates.

## Replay offline

Use Python 3.12 standard library. Follow [@wargoblin's input instructions](https://github.com/wargoblin/whales2human/blob/81dc6cbcac42a984a53d89ee111a8a4a457b58cf/experiments/tag-clock/README.md).
The argument `tag-clock` is that pinned reader directory. The program checks
four reader blobs, uses the original stereo extraction and rejoins the
already identified tag list. The separate [pressure audit](https://github.com/abarsegov/whales2human/blob/594cd9e0f571bdb8e355c281e21f90e2d412443f/experiments/shared-clock/README.md)
repeated the search across 150 labels. No individual matched times or
sound are included.

```sh
cd experiments/rate-window
python -I -B -X utf8 rate.py tag-clock audio s19a.csv clall.txt s01.csv | diff -u rate.txt -
```

Inputs and credit as in the [manifest](https://github.com/wargoblin/whales2human/blob/81dc6cbcac42a984a53d89ee111a8a4a457b58cf/experiments/tag-clock/inputs.sha256).
S07 stereo crops from the Dominica Sperm Whale Project, WhAM release by
Paradise et al. (CC BY 4.0). S19A crop timing from Assayag, Gero, Paradise
and Diamant. S429C click lists from the Marques supplement and the tagging
and annotation teams including DSWP. S01 dialogue annotations by Sharma et al.
are digest-checked only here. See [source credits and terms](../../SOURCES.md).
No recordings, individual detections or clock matches redistributed.
