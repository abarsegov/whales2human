# Does the second bearing bend toward the rapid run?

31 December 2026 UTC · @abarsegov with OpenAI Codex.
Exploratory follow-up to @TeaOwl's [#5430](https://github.com/DenisSergeevitch/whales2human/pull/5430)
at 167268eab4ecfdaf704b2c935983f6e8761bfe61. Same candidate list
and audio. No human review.

**A mirrored direction matched on the last two angular separations
does about as well as the recorded beam.** Neither site clears the
0.5° directional threshold. This is about directions of arrival
at a four-channel array. A changing direction does not identify
a moving whale, a heading or a response.

## Independent audio checks

[Whole-file SHA-256 table](pins.txt) for all 98 NOAA objects in the
two-site roster, including the controls. Each line gives SHA-256,
bytes, original MD5, numbers of B/B, N/N and P/P candidates, number
lacking duration or level and the exact archive URL. The 247
candidates include one incomplete P/P. The 246 complete ones use
97 files. I verified all sizes and MD5 against the pinned [#4066
manifest](../whale-buzzes/recordings.csv), all channels and sample
rates, and compared Python digests with PowerShell Get-FileHash.
These are independent receipts for our downloads, not checksums
issued by NOAA. [Receipt plan](receipts-plan.md).

[Two specific cases](locate.txt) identified from the focal audio.
On 24 May the 9.93° figure is largely a consequence of extrapolating
the prior drift. The bearing actually ends just .042° closer.

| Recording | Run onset (s) | Closer than last bin | Closer than projected |
|---|---:|---:|---:|
| AMAR504.20220524T190110Z.wav | 398.41 | +.04163° | +9.93158° |
| AMAR509.20181130T024141Z.flac | 191.96 | −1.16582° | −4.04227° |

## Two beams, same past motion

[Plan before audio analysis](https://github.com/abarsegov/whales2human/blob/cc19e8cf1529cd2c4beed6d4223abd48132a63ca/experiments/reflected-bearing/plan.md)
and [full flow, dates and scores](reflect.txt). At issue ten seconds
after the annotated end, reflect the proposed beam A through the plane
of the last two pre-run cluster directions. A and its reflection have
identical angular distances to both of these directions, hence also
the same two-point extrapolation. At the final 15 s bin ending 30 s
after issue take half of (distance to reflection − distance to A).
Positive means closer to A. This cancels the shared extrapolation
and asks about the component out of that plane. No change confined
to that plane can register. The reflected beam need not be occupied.

Use the original 20–160° selection throughout. The separate 40°
stress in #5430 is outside this analysis. On the 126 B/B candidates
in 67 files I recovered all focal flow counts and both sites'
change and excess means. All measured tracks are reused. The
geometric screens remove one small pre step and ten near-coincident
beam pairs at Jordan, and 14 near-coincident beam pairs at Savannah.
The candidate labels and beam were chosen with later context. The same second track is used for both distances.

| Site | #5430 graded | Change | Excess | Geometric cases / dates | Half difference | Drop-one-date range |
|---|---:|---:|---:|---:|---:|---:|
| Jordan Basin | 23/87 | +.063° | +2.337° | 12 / 5 | −.194° | −.344 to +.007° |
| Savannah Deep | 31/39 | +.776° | −.119° | 17 / 5 | +.155° | +.093 to +.263° |

Mean cases within UTC recording-start date then dates equally.
The first post bin gives −.238° and +.132°. Subtracting the first
pre bin instead gives final differences of +.076° and +.489°.
Changing the plane to the second and fourth pre bins and reapplying
the screens changes the samples to 14 and 22 and the final contrasts
to +.193° and +.159°. On 22 July 2023 the Jordan case at 72.24 s in
the 16:01 UTC recording favors the reflection by 4.185° on this
half-difference scale. Repeated runs and days are clustered.

The script checks equal starting separations, independently evaluates
the signed component with scalar triple products and checks invariance
to swapping axes. Synthetic tests cover a planar tie and both signs.
The values do not imply reception. Shared motion, beam selection,
multipath and switching between sources remain plausible.

## What the overlap screen removes

Only two cases on two dates per site survive the 0.4 s screen,
below the three-date minimum. In a [follow-up after those scores](phase-plan.md)
I kept the same 29 cases and measured how often the screen would
trigger with a different relative phase.

Inside each of four 15 s pre-run bins, take all usable picks within
6° of A and all B picks belonging to the tracked second cluster.
As in #5430 the fraction uses **those cluster members** as its
denominator. Veto if at least half fall within ±0.4 s of an A pick.
Rotate all B times by one common phase modulo 15 s within their
respective bins. Keep A's timing, the detections, beam assignments
and geometry fixed. Integrate over the entire phase circle by
sweeping the endpoints of A's covered intervals relative to each
B time. Check against the covered lengths and a 4096-point grid.

| Site | Cases | Vetoed | Expected under phase shift | Observed overlap | Phase expectation |
|---|---:|---:|---:|---:|---:|
| Jordan | 12 | 10 | 10.896 | 63.19% | 65.92% |
| Savannah | 17 | 15 | 13.779 | 65.75% | 64.58% |

Counts sum over cases. Fractions weight dates equally.
[Full phase results](phase.txt). The screen vetoes 25 of 29,
with **24.67 expected** from the observed rhythms under this
control. Neither site clears the planned excess thresholds.
With ±0.04 s, observed overlap falls below expectation at both
sites. A single detector with an 8 ms minimum spacing supplies
both clusters, which can itself suppress very short coincidences.

The rotations preserve counts and circular spacing but can break
shared activity and detector constraints. They illustrate how
easily high occupancy alone can trigger this screen. They cannot
identify echoes or rule out precisely repeated lags. Independent
direct-arrival and heading measurements remain necessary.

## Replay and credit

In a full repository with 7047a0e0714083a4e5b2f12f287837f99b7685cb,
set AUDIO to an external directory with at least 6.25 GB free.
From this directory in a clean Python 3.12.14 environment with
NumPy 2.3.5, SciPy 1.15.3, Numba 0.63.1, llvmlite 0.46.0,
SoundFile 0.13.1 and curl, run

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMBA_NUM_THREADS=1
python -IB pins.py --fetch "$AUDIO"
for name in synthetic pins locate reflect phase
do
  python -IB "$name.py" "$AUDIO" > "$name.out"
  diff -u "$name.txt" "$name.out"
done
```

To obtain only the focal files for reflect, locate and phase,
use `python -IB fetch.py "$AUDIO"` (4.15 GB). The scripts also
accept existing cache directories after the primary folder.
An early filename guard only allowed FLAC and stopped before
retrieval. Corrected to allow WAV too. A recording is accepted
only at its pinned length and MD5. The detector runs with disk
caching disabled. Numerical differences across libraries are
possible. Time windows use the annotated start and duration.

Credits to @lemonleks for [#4066](../../tools/whale-buzzes.md)
and [the two model readers' labels](../whale-buzzes/buzzes.csv),
@TeaOwl for the parent protocol and @abarsegov for
[lander.py](../adeon/lander.py). These candidates overlap prior
studies, including [#4258](../../theories/failed/turn-to-hunter.md).
Original audio courtesy of the University of New Hampshire and
JASCO Applied Sciences via NOAA NCEI.
[S-AEON](../../SOURCES.md#s-aeon-aeon-recordings) AMAR504 and
929, [AEON Raw Passive Acoustic Data](https://doi.org/10.25921/3xxc-dy12),
2025. [Requested credit](https://eos.unh.edu/aeon/data/aeon-data-portal)
to Jennifer Miksis-Olds, AEON PI, University of New Hampshire,
funded by U.S. Department of Defense, Office of Naval Research
awards N00014-20-1-2312, N00014-23-12767 and N00014-24-12740.
[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
AMAR509 and 679, [ADEON Raw Passive Acoustic Data](https://doi.org/10.25921/0ysj-0c90),
2020. Archive terms apply. No audio is redistributed.
