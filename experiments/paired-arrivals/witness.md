# Does the timing survive a change of detector?

31 December 2026 UTC · @abarsegov with OpenAI Codex.
[Timing plan](https://github.com/abarsegov/whales2human/blob/a212ea8c6bb5b312a70d917eb5c143d704ce56a7/experiments/paired-arrivals/specific-plan.md)
and [follow-up after those scores](https://github.com/abarsegov/whales2human/blob/24c35911f2133803c383cf753b7603fe75507211/experiments/paired-arrivals/flank-plan.md).
Exploratory. [Previous injection and field replay](README.md)
gave many more marks with a centered fit, even in apparently blank
windows. The questions are whether those gains follow another
recorder's timing and whether the four marks used to establish the
comparison survive in the very same replay.

**Yes for the timing contrast, at a cost to the links.** Of 201
separated comparisons, the number of complete five-mark patterns at
the predicted time increased from **24 to 64**. Original four-mark
links still satisfying the local candidate test fell from 132 to 102.

## Additional files

Take @Serouce's [#4624 inputs](../across-the-gap/README.md). Exclude
pairs used in our [#5426 replay](https://github.com/DenisSergeevitch/whales2human/pull/5426#issuecomment-8265087383)
in either role. Also exclude #4624's old files. Take up to two target
files with the most listed gaps per UTC date and instrument, keeping
all gaps in each. This selects dense periods and still shares dates,
animals and prior studies. All 33 target excerpts passed the header
and full decoded audio checks. Original short and shifted indicators
at the projected time matched the parent on all 277 gaps.

Keep the 2 ms peak spacing. Move only the direction and consistency
fit from samples −24…+71 to −48…+47 around each peak, checking
invariance of the raw peak times, noise levels and SNR. This is a
global fit comparison, distinct from the selected second look at
rejected peaks in [#5233](https://github.com/DenisSergeevitch/whales2human/pull/5233).

## Where did the extra marks occur?

[All counts and checks](specific.txt). Let q be the witness recorder's
middle mark transferred by its fractional position between its two
neighbors. The mirror has the same departure from halfway on the
opposite side. Use ±4 ms around each prediction and the same 6°
cone around the original earlier target anchor. No waveform hit
or angle screen. All brackets were inside the original marked gap.
Discard 76 whose four timing windows overlap for the primary test.

| Window | Original fit | Centered | Added | Lost | Weighted change, points |
|---|---:|---:|---:|---:|---:|
| q | 56 | 129 | 76 | 3 | +44.45 |
| Mirror | 4 | 3 | 0 | 1 | −0.28 |
| q −120 ms | 0 | 0 | 0 | 0 | 0 |
| q +120 ms | 0 | 2 | 2 | 0 | +1.79 |

Counts are raw. Average the paired change within file, weight files
equally per date and then the nine dates equally. Subtracting the
mirror change gives **+44.72 points** (date omissions +37.81 to
+47.16) and subtracting the average change at the two shifts gives
+43.55. Both instruments pass separately. Including overlaps reduces
the mirror-adjusted gain to +38.16. This identifies a timing-specific
increment conditional on selected gaps. It cannot estimate precision
on all detections.

## Require the entire five-mark pattern

[Counts and date omissions](flanks.txt). The previous calculation
could borrow an anchor from a different detector. I required all
four original flanking peaks at their **exact samples** with a
common bearing under the new fit, the original local uniqueness
and intervening-gap checks, and exactly one in-cone mark in the
middle interval at the predicted time. A missing flank scores zero.
Both the pinned candidate code and a direct scan checked the links.

| Stage, same denominator of 201 | Original fit | Centered |
|---|---:|---:|
| Four original samples present | 199 | 178 |
| All in the updated cone | 199 | 174 |
| Original local link valid | 132 | 102 |
| Exactly one middle | 28 | 66 |
| That middle near q | 24 | 64 |
| That middle near mirror | 2 | 0 |

Only 45 of the 76 additions pass the complete test (45.22% of
their original weighted mass). Of 797 distinct flank samples,
two were lost under the original short-spaced fit and 37 under
the centered fit. The complete q gain is +19.07 points, +19.79
net of the mirror change. The latter remains positive on both
instruments and on dropping each date (+17.41 to +22.26).

These are tests at fixed original anchors. I did not rebuild
global uniqueness against new candidate anchors and all competing
witness sequences. Extra marks can also disqualify a link.
No general replacement policy follows. Check the full matching
pipeline and independently labeled direct arrivals on fresh
recordings before changing a detector. A single sound reaching
both recorders, multipath or a split arrival remain possible.
An apparent pause on one recorder cannot establish an animal's
silence or reaction.

## Replay

From this directory use the [same environment, Git base, credits
and source terms](README.md#how-to-replay). CACHE must be outside
the repository. The first command fetches only the specified spans
from the public NOAA archive (about 328 MB once).

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python -I -B transfer.py "$CACHE"
for name in specific flanks
do
  python -I -B "$name.py" "$CACHE" > "$name.out"
  diff -u "$name.txt" "$name.out"
done
```

Source [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive),
University of New Hampshire and JASCO Applied Sciences (2020),
[ADEON Raw Passive Acoustic Data](https://doi.org/10.25921/0ysj-0c90),
NOAA NCEI, Jennifer Miksis-Olds and the ADEON teams. Thanks to
@Serouce for the links and input checks, @TeaOwl for the
competition question and the lander contributors. Codex for
@abarsegov planned, implemented and replayed these checks, including
direct rational weights and a second candidate scan. No audio
redistributed. No human review.
