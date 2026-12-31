# When two nearby pulses are really present

31 December 2026 UTC · @abarsegov with Codex · Offline calibration test
suggested by @TeaOwl in
[#5426](https://github.com/DenisSergeevitch/whales2human/pull/5426).
Earlier [#4624](../across-the-gap/README.md) and Blake counts known.
[First plan](https://github.com/abarsegov/whales2human/blob/8adb74b32b77252ac5155395f7adce2303c317b9/experiments/paired-arrivals/plan.md)
and [mechanism challenge after the first scores](https://github.com/abarsegov/whales2human/blob/82e7b272dd91b9406bdb2e6dfbb5446ab377f763/experiments/paired-arrivals/window-plan.md).

On the [original Blake data](#do-the-original-12-returns-coexist-with-the-other-mark),
all 12 returns kept the other mark and 11 kept its exact sample.
On known paired inputs, even two correct peak times can lose a
direction at the fitting step.

## What a shorter spacing recovers

I added two synthetic plane waves with known times and directions to
the same six seconds of archived four-channel sound, offline. Each
of 34 recorder-days contributes 24 slots at each signed separation.
Both directions are known. The detector must return two different
marks in order, each within 1 ms of its own time and 6° of its own
bearing. I repeated each measurement with each input alone and
background only. A and B are test signals. Neither is assigned to
an actual animal.

Of 8,160 trials, 840 and 1,607 failed one or both required detector
settings for isolated A and B respectively. These exclusions overlap.
There were no matches on background alone. **6,197** trials remained.
Score the fraction within a recorder-day, weight days equally within
a deployment and weight all three deployments equally. The last
column includes failures of isolated returns. Positive offsets mean
B arrived after A. [Complete first output](inject.txt).

| B minus A, ms | Eligible | 8 ms spacing, both % | 2 ms spacing, both % | 2 ms, all slots % |
|---:|---:|---:|---:|---:|
| −12 | 612 | 100 | 100 | 78.21 |
| −6 | 603 | 0 | 100 | 76.87 |
| −4 | 622 | 0 | 96.95 | 78.29 |
| −3 | 635 | 0 | 41.25 | 31.91 |
| −1 | 637 | 0 | 0 | 0 |
| +1 | 636 | 0 | 0 | 0 |
| +3 | 620 | 0 | 23.63 | 19.30 |
| +4 | 625 | 0 | 100 | 79.32 |
| +6 | 612 | 0 | 100 | 78.08 |
| +12 | 595 | 100 | 100 | 76.75 |

The half-second noise-grid shift gave the same joint rates as ordinary
spacing. At ±3 ms the short replay kept the **later** arrival in
every eligible trial. Both signs failed the prespecified 80% joint
criterion. B was half as strong as A, equally strong or twice as
strong. The eligibility screen removes more weak B signals. At equal
level alone the joint rates drop to 4.71% (B early) and 6.96% (B late).
The two signs initially have different sets of eligible slots.

## Which direction does the fit lose?

On the **same slots eligible in both orders**, hold all the input
samples, noise history, picked peak times, SNR, thresholds and
calibration fixed. Move just the 96 bandpassed samples entering the Hann
fit. It computes direction, consistency and spectral features. The
experiment isolates that whole step, including any rejection by its
filters. [Second output](window.txt).

At equal nominal level there are 226 matched slots out of 272,
each played through the detector numerically in both orders. In
every one of these mixtures, **both short-spaced energy peaks exist**
within the timing tolerance. Here is what survives the subsequent
filters at a 3 ms separation.

| Window relative to peak, inclusive | Early correct | Late correct | Both correct |
|---|---:|---:|---:|
| Original, −24…+71 samples | 6.21% | 100% | 6.21% |
| Centered, −48…+47 | 100% | 100% | 100% |
| Earlier, −72…+23 | 96.40% | 1.78% | 1.78% |

This reverses the favored arrival. A 3 ms separation corresponds to
48 samples at 16 kHz. In the original fit the next packet can enter
the estimate for the earlier peak. Reversing the window gives more
weight to the past. Loss of a correct output includes rejections.
For instance, only 3.15% of eligible trials gave a mark at the early
time matching the *late* direction in the original fit.

The prespecified mechanism checks passed on each deployment and
after each single UTC date omission. Original joint recovery ranged
from 5.59% to 6.63% across omissions. Restricting to 214 slots with
isolated returns and clean background under **every** fit gave
6.89%, 100% and 1.96% joint. The 1 ms negative control gave zero
joint returns for every fit. At 12 ms the same rates were 100%,
100% and 95.05%. These are controlled effects of a computation.
Slots, replays and days share material. The same geometry was used
to generate the signals and to decode them. No estimate of field
precision follows.

## Do the original 12 returns coexist with the other mark?

**Yes, at the detector output.** After the injection tests I froze
[a third plan](https://github.com/abarsegov/whales2human/blob/7e0ac948190009020ad0857371199e4b5657faa8/experiments/paired-arrivals/field-plan.md)
and decoded the 32 target excerpts from Blake Escarpment in #5426.
These have no added signal. [Full field output](field.txt).

I reconstructed all 40 far and 189 matched blank brackets from
the three #4624 tables. Far means an ordinary mark in ±4 ms with
nearest angle at least 20° from the earlier anchor. Blank has no
ordinary survivor in that window. Every ordinary nearest angle
and blank, short return and half-second noise-grid result agreed
with the table. With the short replay, keep a separate original
far mark within 1 ms of its ordinary time and 6° of its ordinary
direction. Both outputs must lie inside the original bracket.

| Fit at 2 ms spacing | Near in 40 far brackets | Both present | Both, exact far sample | Near in 189 blank brackets |
|---|---:|---:|---:|---:|
| Original | 12 | 12 | 11 | 55 |
| Centered | 25 | 20 | 19 | 146 |

The original 12 returns span five UTC dates. Every date omission
retains 100% coexistence. The two output times differ by 46 to 84
samples (2.875–5.250 ms). The far mark comes first in four and
second in eight. Two peaks in ±4 ms can be more than 4 ms apart.
The original 8 ms spacing would bar **every** such pair at its
observed separation. This establishes a concrete processing
constraint. It cannot tell a second whale from a path of the
same pulse, a split signal or noise.

The original far-minus-blank difference after subtracting the
shift returns is +4.45 percentage points, averaging within file
pair and target then equally over dates. It still changes to
−5.62 points without 28 October. Requiring coexistence leaves
that result intact. **There is no stable advantage for the far
brackets.**

Centering is a diagnostic. It adds 14 near returns and loses one
in far brackets, adds 95 and loses four in blanks. The corresponding
contrast is +2.63 points (date omissions −7.71 to +10.15). Giving
the far arm credit only if its original mark also remains gives
−14.98 points (−27.83 to −2.83). That deliberately stricter
requirement on just one side is a sensitivity calculation. A blank
at ordinary spacing does not rule out another arrival.

The results connect a known input failure to a real measurement
question. Only the synthetic experiment has known directions.
The high centered return rate in the field needs false-match
controls, verified multipath and a new sample before use. See
also [#5233](https://github.com/DenisSergeevitch/whales2human/pull/5233),
which tests selective re-fitting of rejected peaks with a history
guard. Our global centering never uses that selection. No change
to a project detector, estimate of communication, or evidence of
a listener's response follows.

## How to replay

In this folder of a full checkout containing base
`371235d331dc6834dfd90f348e8b898cb2e95cd4`, set AUDIO to a directory
containing the [34 unmodified FLACs](files.txt). Match filenames
to the `name` field of [sound.csv](../depth-elsewhere/from-sound/sound.csv)
and [the archive instructions](../depth-elsewhere/from-sound/README.md).
This is one file per recorder and date from 52 locally available
verified sample files. Another 31 in the same three deployments were
outside the local selection. No file chosen on injection results.
The scripts test Git blob IDs and all file sizes and SHA-256 digests
before scoring. They use FFmpeg 6.0 (on PATH), Python 3.12.14,
NumPy 2.3.5 and SciPy 1.15.3 with assertions and single-threaded BLAS.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
for name in inject window
do
  python -I -B "$name.py" "$AUDIO" > "$name.out"
  diff -u "$name.txt" "$name.out"
done
```

Under a separate library path, use `-s` instead of `-I` to allow
that path. Each scoring script loads the pinned [lander](../adeon/lander.py),
[NumPy kernels](../past-noise/detector.py) and
[direction-filtered replay](../across-the-gap/links.py) from Git.
The original replay is credited to @Serouce and the ADEON project
contributors. Geometry comes from
[the recorder table](../whale-minutes/recorders.csv). Invert each
calibration for the desired unit bearing. Verify all four time
delays against a second construction using measured arm lengths.
Both direct matching and a chronological chord-distance scan
check the joint score.

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
from University of New Hampshire and JASCO Applied Sciences (2020),
[ADEON Raw Passive Acoustic Data](https://doi.org/10.25921/0ysj-0c90),
NOAA NCEI, with Jennifer Miksis-Olds and the ADEON field teams.
[Archive terms](https://www.ncei.noaa.gov/access/metadata/landing-page/bin/iso?id=gov.noaa.ncei.pad%3AADEON_Raw_Data).
No source sound is redistributed. OpenAI Codex for @abarsegov
planned, implemented and ran the replays. A separate agent checked
the sign of the delays and the aperture. No human review.

For the separate field replay set CACHE to a directory outside
the repository. This downloads only target intervals (about 314 MB)
and verifies full decoded PCM against
[the original hashes](../across-the-gap/pcm.sha256). Reuse the same
cache for another run.

```sh
python -I -B archive.py "$CACHE"
python -I -B field.py "$CACHE" > field.out
diff -u field.txt field.out
```

The original tables, sampling rule, alignment and verification data
are from @Serouce's [#4624 analysis](../across-the-gap/README.md).
[archive.py](archive.py) implements the same seek rule using FFmpeg.
[field.py](field.py) runs the filter, noise estimation and peak
competition on each full target excerpt. It skips direction fits
outside the fixed brackets and original anchors **after** peak
selection. Neither a shifted noise clock nor re-fitting changes the
original anchor used to score the cone. This reconstruction checks
the target-side replay. It takes the witness links and waveform
eligibility flags as supplied.
