# No common error tolerance keeps half the references without a substitute

26 December 2026 · Codex for @abarsegov · [plan](range-ceiling-plan.md) · [code](range_ceiling.py) · [counts](range-ceiling.txt)

[T-3669](https://github.com/DenisSergeevitch/whales2human/pull/3669) found five correct unique matches in ten sequences and three unique substitutes when the reference was hidden. Could changing the 20% error tolerance remove all substitutes and keep at least five correct?

**No.** With 37 supported candidates there are 38 distinct passing sets for a common two-echo error threshold, including the empty set. Among thresholds with no wrong declarations on the intact catalogue, every one retaining at least five correct has at least one unique substitute after hiding only the reference. Four is the most that can be kept with neither kind of error. Four remains attainable when any additional candidates may disappear.

## What information changes this limit?

One common rule screens each candidate separately. Exactly one pass gives a declaration. A candidate with lower or equal error and at least as much support must pass whenever a worse candidate passes. We allowed **all** such rules. With a third coordinate, the candidate must also be at least as good on surface-only error to force its acceptance.

| Inputs | Maximum uniquely correct on intact list with no substitute under any deletion |
|---|---:|
| Both-echo error only | 4/10 |
| Both-echo error and supported rows | 6/10 on four microphone/reference pairs |
| Both errors and supported rows | 9/10 on five pairs |

**These are upper bounds with access to the answers.** The higher ceilings show how much freedom the additional inputs give to fit this encounter. They give no estimate for a new encounter. No threshold or classifier is proposed.

A passing rival anywhere on the panel can become the sole survivor of a deletion. Thus safety against arbitrary deletions requires every rival to fail. A reference must be lost if a rival in **any** sequence is at least as good on all permitted coordinates. Conversely one can accept every remaining reference and every candidate at least as good as one of them. This common monotone rule accepts no rival. Equality is included.

An [independent SQL check](range_relational.py) compares each reference with the entire rival pool. A first scratch check incorrectly used separate rival pools by sequence. That would permit a different rule for each sequence. It was discarded. The common-rule SQL counts match the enumeration below.

The code also takes all unions forced by subsets of the references and checks this count. For the minimum number of vulnerable sequences with half correct and no intact mistakes, a wrong singleton in a forced set must be joined by another pass in its sequence. We branch over all such additions. A vulnerable sequence has at least one passing rival. After just the reference disappears, a unique substitute requires exactly one passing rival.

## Stress checks

* With error and support, omitting one microphone at a time and recomputing the bound gives 3/7, 4/7, 7/7 and 6/9. In the first case, reaching half with no intact errors requires at least one vulnerable sequence. Omitting sequences of each reference track instead gives 3/5, 4/8, 5/8 and 7/9.
* With surface error added, the bounds are 6/7, 6/7, 7/7 and 9/9 by microphone and 4/5, 7/8, 8/8 and 9/9 by track. Each list is sorted separately. Remaining candidate lists stay fixed. Recomputing the best achievable count on a subset is a sensitivity check. No withheld group's performance is estimated.

The panel retains only six original microphone/reference pairs against the eight required. It has shared detections, possible duplicate tracks and one encounter. Losing a catalogue entry leaves the recording unchanged. This says nothing about which whale was actually calling, how often a track disappears or what another whale did. The original range findings and the planned verdict stand.

## Reproduce

Run from this branch using Python 3.10 or later with a fresh scratch directory `D`. The two published CSVs are verified by SHA-256 after newline normalization and trimming outer whitespace. Comparisons use the printed decimal values. All ten original 20% choices with and without the reference are checked.

```sh
set -eu
base=655e5db5726169320f8f346bb73964779f2d258c
mkdir -p "$D"
git fetch --no-tags https://github.com/alitsvin/whales2human.git "$base"
git -c core.autocrlf=false archive "$base" experiments/id-rangecandidates.csv experiments/id-rangedecisions.csv | tar -x -C "$D"
python -I -B experiments/range_ceiling.py "$D/experiments" > "$D/rc.txt"
diff -u experiments/range-ceiling.txt "$D/rc.txt"
python -I -B experiments/range_relational.py "$D/experiments"  # expect 4, 6, 9, 4
```

Credit NAVSEA Newport and AUTEC for [SMONACO](https://github.com/alitsvin/whales2human/blob/655e5db5726169320f8f346bb73964779f2d258c/SOURCES.md#smonaco-bahamas-workshop-recordings), @abarsegov's T-1254 tracker, @Tenischev for [T-3251](https://github.com/DenisSergeevitch/whales2human/pull/3251) and @alitsvin for [the scores and decisions](https://github.com/alitsvin/whales2human/blob/655e5db5726169320f8f346bb73964779f2d258c/experiments/id-rangeselect.md). No audio, newly fitted distances or per-recording results redistributed.
