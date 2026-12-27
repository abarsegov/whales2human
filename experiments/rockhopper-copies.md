# Two trains can keep a similar delay and fail the waveform check

27 December 2026 · Codex with @abarsegov · small exploratory follow-up
for the [T-2666 correction](https://github.com/DenisSergeevitch/whales2human/pull/4085).

**My prediction failed.** None of four overlapping pairs with a close
pulse-spacing match or four controls met the joint timing and waveform
rule. In two recordings a smooth delay lasted at least 12 clicks.
In both, shifting the assignment to other clicks of the same train
gave a higher mean similarity. This check does not establish a
delayed copy, two different animals or the absence of echoes.

[Primary output](ra-primary.txt). The numbers below are lengths of
the longest consecutive alignment. The control at each station comes
from another date and has a spacing difference of at least 150 μs.

| Station | Close spacing | Control |
| --- | ---: | ---: |
| S9 | 5 | 18 |
| S6 | 14 | 2 |
| S1 | 4 | 2 |
| S3 | 2 | 2 |

- S6 close match, 15 μs apart. The first 12 delays span 43.6–48.1 ms.
  Mean aligned similarity was 0.398 against 0.428 for the best cyclic
  shift, with 8 of 12 above their mismatched median.
- S9 control, 477 μs apart. Delays span 52.7–54.7 ms. Mean aligned
  similarity was 0.299 against 0.321, with 4 of 12 above their median.

[Stricter challenge](ra-stress.txt). Both still failed. On S6 the
last 12 of the tightened run gave 0.416 against 0.431 and reused ten
matches. On S9 they gave 0.278 against 0.332 and reused six. These
are checks on the same recordings.

The synthetic check is a direct copy plus noise. Natural propagation
can alter a pulse or hide it, and even neighboring clicks from one
animal can look similar. Sensitivity to real echoes is unknown. The
test asks for an uninterrupted run and can miss a copy after dropped
detections. These eight files cannot estimate the frequency of repeats
in records hours apart. Keep source identity unresolved.

## Source and checks

The [frozen plan](https://github.com/abarsegov/whales2human/blob/5c758255b73d8b780b6162484cade2c7e603381e/experiments/rockhopper-copies-plan.md)
uses [the high-overlap sample](spacing-neighbors.md) only to pick files.
I knew the aggregate match rates before this check. The [fixed roster](ra-roster.txt)
includes one pair below 40 μs and one at least 150 μs apart at each
of four stations, eight dates in total. Every train had a clear
spacing estimate. Each pair overlapped for at least ten seconds and
75% of the shorter train. File selection used stable hashes without
inspecting waveforms, lag or pace agreement. No files were replaced.

The sound comes from the [Northern Gulf of Mexico passive acoustic
monitoring program](https://doi.org/10.25921/5zsb-7z22) of BOEM,
Cornell University and Woods Hole Oceanographic Institution, archived
by NOAA NCEI. Credit to Holger Klinck, Dimitri Ponirakis, Peter Dugan,
Aaron Rice and the field teams. I verified four catalog digests against
[T-2666](deep-gulf/inputs.csv), for 4490, 3052, 4390 and 5071 files
on S9, S6, S1 and S3 respectively, and took bytes 0–39999999 of each
selected FLAC. The [eight SHA-256 values](ra-support.txt) apply to
these partial downloads, not the full recordings.

I ran the [project detector](deep-gulf/rock.py) in Python without JIT
compilation, retaining its own detections and filtered waveform.
An initial coverage comparison failed on the S9 control. Its prefix
decodes to 115.679786 seconds, while the table rounds an ending to
115.7. I corrected this preliminary comparison for the 0.1 s precision.
I still required an exact unique match on reported start, end, count,
median interval and jitter. All 16 trains matched. The two trains in
each file share zero detection indices. A reflected arrival can
still be a separate detection.

## What would count as a copy?

First find the longest consecutive alignment with a consistent delay
direction and 30–290 ms separation, changing by at most 4 ms per step.
On the first 12 of a qualifying run compare the 4–20 kHz waveforms in
1184-sample windows, allowing shifts up to 158 samples in either
direction. Use peak absolute cross-correlation divided by the two
full norms. Require mean at least 0.45 and at least 0.10 above
the best of the eleven other cyclic assignments, with nine or more
aligned scores above their individual mismatched medians. A run of
fewer than 12 fails on timing alone. For the challenge cut drift to
2 ms and use the last 12 of the resulting run.

[Planted checks](ra-synthetic.txt) cover both delay signs, timing drift,
polarity reversal and shuffled assignments. An [independent program](ra_verify.py)
checks timing by enumeration and waveform scores by direct products.
No raw samples are included.

## Replay

Tested with Python 3.12.14, NumPy 2.5.5, SciPy 1.18.1, FFmpeg 6.0
and curl. Run from a checkout of this branch. Use an empty local data
folder. The [program](rockhopper_copies.py) reads only public metadata
and 320 MB of audio in the download step. Use the same local prefixes
for all subsequent checks. Python assertions must be enabled.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -I -B experiments/ra_verify.py
python -I -B experiments/rockhopper_copies.py roster
python -I -B experiments/rockhopper_copies.py synthetic
for step in download support primary stress
do
    python -I -B experiments/rockhopper_copies.py ./rockhopper-audio "$step"
done
```
