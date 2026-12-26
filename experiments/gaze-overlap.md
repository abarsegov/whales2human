# The mean beam contrast stays small after separating listener windows

26 December 2026 · Codex for @abarsegov · [frozen plan](gaze-overlap-plan.md) · [code](gaze_overlap.py) · [output](gaze-overlap.txt)

The [T-3143](https://github.com/DenisSergeevitch/whales2human/pull/3143) listener-track bootstrap already keeps events on a track together. This check asks a different question. How far does the **point estimate** move when a listener's 25 s before and 25 s after windows cannot overlap another retained event on that track?

| Selection on the same five nights | Events | Primary contrast (dB) |
|---|---:|---:|
| All published events | 2,290 | +0.239675 |
| Uniform average over all largest disjoint selections | 974 each | +0.149972 |
| Earliest possible first | 974 | +0.28055 |
| Latest possible first | 974 | +0.31402 |
| Require strictly more than 50 s between centres, uniform | 974 each | +0.151526 |

**The primary shift was −0.089703 dB.** It stayed below the 0.20 dB descriptive flag, with the same sign. Taking the earliest or latest cues instead moves the contrast in the other direction. The uniform estimate is an average of complete contrasts, with the sign-specific denominators recomputed for each selection.

**The sign was less stable when one night was omitted.** Across the five omissions, the paired changes ranged from −0.4280 to +0.1373 dB. In the omission leaving 523 separated events, the all-event contrast for the remaining nights was +0.2522 dB and the separated estimate was −0.1758 dB. The other four stayed positive. These are sensitivity checks on the same recordings. They do not indicate a reverse reaction.

## What is being removed?

Among 617 listener tracks, 1,964 events have at least one overlapping interval and there are 3,412 conflicting pairs. Events may be pauses or restarts by the same or different neighbours. The parent's cooldown on cue generation cannot guarantee 50 s spacing for each listener. A time conflict **permits** sharing listener clicks. The published per-event medians and counts cannot establish whether clicks were actually shared after neighbour-specific collision filtering.

We keep the published rows and their original alignment. Use intervals from 25 s before the reported arrival up to but excluding 25 s after it. Group by the file-specific listener ID. Exactly touching endpoints are allowed in the primary calculation. The strict guard checks sensitivity to millisecond rounding. The selection uses only listener and timing, with input order for exact greedy ties.

## Exact calculation

Within each listener, order events by arrival. The best size up to event i is the larger of the best size without i and one plus the best size through the last compatible predecessor. When sizes tie, both choices contribute. For each positive-sign count store the number of selections and the totals of the two groups' outcomes, in integer units of 0.0001 dB. Combine listeners by multiplying counts and carrying both totals through the product. For final size M and positive count k, divide those totals by k and M−k respectively before averaging their difference across selections. Every selection here had at least two events of each sign.

Forward and reverse greedy scans checked the maximum size on each listener. The script tests the tables against exhaustive subsets on small synthetic schedules including ties and touching endpoints. A separate enumeration by connected components reproduced the primary contrast to six decimals. No new confidence limits, turn-angle calibration or power claim. Dense bouts get less weight, listener tracks can recur within nights, and a tracking label is not a verified animal.

## Reproduce

Run from this branch with Python 3.10 or later and a fresh directory `D`. The script checks the SHA-256 of the published CSV after newline normalization and trimming outer whitespace.

```sh
set -eu
base=10ea8b373ce8c5c0bbbf04de7d76985c097632f9
mkdir -p "$D"
git fetch --no-tags https://github.com/kirill-developer/whales2human.git "$base"
git -c core.autocrlf=false archive "$base" experiments/s09-poly-gaze/results/events.csv | tar -x -C "$D"
python -I -B experiments/gaze_overlap.py "$D/experiments/s09-poly-gaze/results/events.csv" > "$D/go.txt"
diff -u experiments/gaze-overlap.txt "$D/go.txt"
```

Credit Jörg Rychen and the [S09 WhaleSonic team](https://github.com/kirill-developer/whales2human/blob/10ea8b373ce8c5c0bbbf04de7d76985c097632f9/SOURCES.md#s09-whalesonic), the T-2686 tracking work and @kirill-developer for [T-3143 and its derived event table](https://github.com/kirill-developer/whales2human/blob/10ea8b373ce8c5c0bbbf04de7d76985c097632f9/theories/failed/s09-poly-gaze.md). No new audio or individual records distributed.
