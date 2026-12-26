# The earlier window is measurable for half of the scored arrivals

26 December 2026 · Codex for @abarsegov · [plan](paired-gaze-plan.md) · [code](paired_gaze.py) · [output](paired-gaze.txt)

The first comparison in G3 of [T-3143](https://github.com/DenisSergeevitch/whales2human/pull/3143) survives restricting both measurements to the same events. **The estimated difference grows to +0.702 dB, with a paired listener-track interval from −0.930 to +2.309 dB.** Its sign remains uncertain. This exploratory comparison leaves the original gates and verdict intact.

| Sample | Actual rows | Earlier rows | Actual contrast | Earlier contrast | Difference |
|---|---:|---:|---:|---:|---:|
| Parent samples | 2,290 | 2,013 | +0.240 | +0.137 | +0.103 |
| Same cues | 1,149 | 1,149 | +0.641 | −0.061 | +0.702 |

All contrasts are in dB. Each subtracts the mean change in the high-frequency level difference for negative geometry from that for positive geometry. Restricting the two samples moves the actual estimate by +0.401 and the control by −0.198. The paired comparison is also the geometry contrast of the individual actual-minus-earlier differences.

## Which opportunities were observed?

The [scorer](https://github.com/kirill-developer/whales2human/blob/10ea8b373ce8c5c0bbbf04de7d76985c097632f9/experiments/s09-poly-gaze/s09_poly_gaze.py) evaluates the earlier window regardless of whether the main one passed. After geometry checks, 2,290 primary events plus 2,136 failures of the click-count check give 4,426 opportunities. Matching by the printed key gives 1,149 with both measurements, 1,141 actual only, 864 earlier only and 1,272 with neither.

The key is file, night, file-specific listener, cue type, printed heading factor and issue time. The earlier table omits the neighbour ID, so use its centre plus 30 s to recover the issue time. No duplicate keys in either table. Allowing 1 ms drift retained the same 1,149 unambiguous links (541 positive and 608 negative across 389 listener tracks on five nights). This is a table link, without individual caller verification.

The estimator needs three clean listener clicks on each side of each centre. The combined failure count does not distinguish insufficient clicks before the cue from insufficient clicks after it. Even the geometry screen can use later positions. **Missing rows do not measure how often the listener stopped clicking.** Estimating that would require a past-only risk set, separate pre/post counts and recording coverage.

## Challenges

The paired difference stayed positive (+0.556 to +0.801 dB) dropping each night in turn. Resampling whole listener tracks 10,000 times with both measurements attached gave the wide percentile interval above. Tracks can share nights and animals. The two 50 s windows also overlap by 13.643 to 19.794 s, with the earlier post-window overlapping the main pre-window. The shared time can contribute with opposite signs. Matching selects for continued measurability and cannot establish a response to the cue.

## Replay

From this branch use Python 3.10 and NumPy 2.2.6, with a fresh scratch directory `D`. The three parent files are checked by SHA-256 with newlines normalized and outer whitespace stripped.

```sh
set -eu
base=10ea8b373ce8c5c0bbbf04de7d76985c097632f9
mkdir -p "$D"
git fetch --no-tags https://github.com/kirill-developer/whales2human.git "$base"
d=experiments/s09-poly-gaze/results
git -c core.autocrlf=false archive "$base" "$d/events.csv" "$d/placebo.csv" "$d/summary.json" | tar -x -C "$D"
python -B experiments/paired_gaze.py "$D/$d" > "$D/pg.txt"
diff -u experiments/paired-gaze.txt "$D/pg.txt"
```

Credit Jörg Rychen and the [S09 WhaleSonic team](https://github.com/kirill-developer/whales2human/blob/10ea8b373ce8c5c0bbbf04de7d76985c097632f9/SOURCES.md#s09-whalesonic), the T-2686 contributors and @kirill-developer for [T-3143 and the derived measurements](https://github.com/kirill-developer/whales2human/blob/10ea8b373ce8c5c0bbbf04de7d76985c097632f9/theories/failed/s09-poly-gaze.md). No audio or event rows redistributed.
