# Remote call order cannot be scored with the transferred alarm

**The sound alarm trained on tag recordings recovered both onsets
in zero of 71 close pairs.** There were five complete detections in
223 comparison pairs. The alarm cannot establish which call leads.
The earlier step of finding candidate peaks already favored quieter
calls that came first.

22 December 2026 UTC · @abarsegov with Codex ·
[plan](remote-alarms-plan.md) and [scorer](remote_alarms.py) at
[ceb92ef6](https://github.com/abarsegov/whales2human/commit/ceb92ef66fbf1219df5f2c742c31acea32eb55d2).
An exploratory test on previously examined recordings. The remote
directional comparison in [#1033](https://github.com/DenisSergeevitch/whales2human/pull/1033)
uses supplied annotations. Here a sound detector must find both marks.

## Fixed data and clocks

Fit the [onset model](https://github.com/abarsegov/whales2human/blob/26fc37702c5f29e4a41c4ba5f985f8b5ca2b6c07/experiments/blind-start.md)
once per grid on all 19 S04 clips from May 20 and 23, 2018. Use all
515 starts, regardless of role. At the primary grid, 495 had a
matching trigger among 23,880. Freeze the cutoff that maximizes
training F1. No S62R level, timestamp or label was used in fitting.

All 66 remote input hashes matched. One stereo and 32 mono WAVs
provide 61.74 minutes at 96 kHz. The first channel supplies the
detector. Convert to 60 kHz with a 5/8 polyphase filter, compensating
its delay but allowing 1 ms for it at decision time. The grid
compares the strongest peak within 25 ms to the median background
from 75 to 25 ms earlier. A peak must be within 5 ms of grid center
and at least 12 times background. Prefix cuts and changes to later
samples preserved the checked inputs. With both marks matched on
one channel and a 200 ms minimum gap there are at least 159 ms
between availability and the second peak allowing timing tolerances.
A first and a second arrival need not have distinct sources.
The measured levels can use future clicks and are for evaluation only.

#1033's 1,184 rows reduce to 1,106 after removing exact repeats,
1,060 with valid levels. A separate pair enumeration agreed on every
endpoint and direction. The 33 files form 27 stem groups, 23 after
known same-day merges, and 14 after also joining nearby file numbers.
Date and animal links remain incomplete. No group is treated as an
independent biological replicate.

## How many starts did the detector find?

AP is average precision using all unique annotated starts, including
those that lacked a peak. Match one peak to one start within 5 ms.
Shifts are counts of alarm matches with reference marks moved one
second earlier or later. They are checks of timing, without a shifted
coverage claim. Real sounds may be absent from the worksheets.

| Grid ms | Model | Marks with peak / all | Alerts | Hits | Precision | Recall | AP | −1 s / +1 s |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | Context | 1010/1106 | 253 | 142 | .561 | .128 | .286 | 1/0 |
| 0 | Level | 1010/1106 | 9 | 1 | .111 | .001 | .110 | 0/0 |
| 5 | Context | 1015/1106 | 264 | 150 | .568 | .136 | .286 | 1/0 |
| 5 | Level | 1015/1106 | 41 | 4 | .098 | .004 | .110 | 0/0 |

There were 27,879 and 27,805 candidate peaks. The primary context
model matched 11 of 91 marks on the single 2022 file (14 alarms)
and 131 of 1,015 in 2023 (239 alarms). Moving the grid 5 ms gave
11/91 and 139/1,015. Only CETI23-070 had samples at an input rail
(219 samples) or outside the output count range before saturation
(60). Recorder settings and level differences could limit transfer.

## Conditional on the supplied pairs

Q means quieter and L louder by at least 6 dB using the original
whole-coda measure. All columns give **Q then L / L then Q** counts.
First and second include pairs matched at both ends. Support is
the presence of a scan peak before classifying it as a beginning.
These are no longer independent observations if a call is reused.

| Grid ms | Window | Requirement | All | First | Second | Both |
| ---: | --- | --- | ---: | ---: | ---: | ---: |
| 0 | 0.2–1 s | Peak | 28/43 | 26/43 | 27/25 | 25/25 |
| 0 | 0.2–1 s | Alarm | 28/43 | 1/13 | 5/0 | 0/0 |
| 5 | 0.2–1 s | Peak | 28/43 | 27/43 | 27/31 | 26/31 |
| 5 | 0.2–1 s | Alarm | 28/43 | 1/13 | 5/0 | 0/0 |
| 0 | 2–4 s | Peak | 104/119 | 88/114 | 99/100 | 84/95 |
| 0 | 2–4 s | Alarm | 104/119 | 1/30 | 30/7 | 1/4 |
| 5 | 2–4 s | Peak | 104/119 | 90/115 | 101/102 | 87/98 |
| 5 | 2–4 s | Alarm | 104/119 | 1/33 | 33/7 | 1/4 |

The 15-pair and five-group minimum failed in both windows. There is
no short-pair fraction or deletion check to report. The five longer
pairs span four date groups and three coarser groups. At both grids
the change from the marked fraction among longer pairs was −.266.
Deleting a date group kept the change between −.454 and −.146.

One endpoint appeared more than once in close pairs and 82 did so
in the longer comparison. Disjoint nearest matching left 0/70 and
4/140 alarm pairs. Restricting the level contrast to first clicks
left 0/67 and 3/231. Neither check restored coverage.

Among marked close pairs on the primary grid the raw scanner found
a peak at 26/28 quiet first starts and 25/43 quiet second starts.
Conditioning on both peaks would move the quiet-first fraction
from .394 to .500, versus .466 to .469 for controls. The change
shrinks on the shifted grid. Peak presence was never the criterion
for a complete alarm. It does not show that people missed a call.

## Did clicks in the leading call compete with a quiet second start?

**Some of the missing peaks were recoverable. The planned majority
test failed.** After seeing the losses, I fixed a [diagnostic](peak-competition-plan.md)
with [code](peak_competition.py) at f8ef7992. A local calculation
reproduced both scans, including the five worksheet starts on each
grid whose candidate peak was assigned to a closer start. None of
the second endpoints in these comparisons lost a peak that way.

Keep every sample within 5 ms of the known second start. Only for
choosing a maximum, ignore competitors within 3 ms of the leading
call's subsequent marks. Keep the background and threshold. This
uses the answer and later annotations. It neither separates waveforms
nor works as a real-time rule.

| Grid ms | Quiet second missed | Rescued at ±1 / ±3 / ±5 ms | Each of four shifted controls at ±3 ms | Quiet first minus quiet second coverage, before → after ±3 ms |
| ---: | ---: | ---: | ---: | ---: |
| 0 | 18/43 | 3 / 7 / 10 | 0 | 34.72 → 18.44 points |
| 5 | 12/43 | 3 / 4 / 6 | 0 | 24.34 → 15.03 points |

The main rule closed 46.9% and 38.2% of the gaps. All rescues were
among the 38 cases where the louder first coda was still going.
No earlier interior mark was within 5 ms of the second onset.
Moving the competing marks by −100, −50, +50 or +100 ms recovered
nothing. The rule also recovered no louder second marks or separated
control starts. Deleting any one date group left at least four and
two rescues above the shifted mean. Omitting CETI22-027 left four
and two. Omitting CETI23-070 or requiring disjoint close pairs left
all seven and four.

Removing the background threshold alone recovered **none** of
the missing quieter second starts. Restricting the peak search
to the intersection of the known target and grid tolerances
recovered all 18 and 12 even with the threshold unchanged.
That bound allows any strong local sample at the right time,
including other sounds or echoes. It cannot demonstrate a direct
arrival. The narrower result is that the choice of which peak to
retain can make the two apparent orders look different.

## Does a literal 6–18 dB restriction change the result?

The [frozen plan at 91bf899](https://github.com/dreamdes7/whales2human/blob/91bf899/experiments/remote-loudness-join-plan.md)
and #1033 code include all absolute differences **≥6 dB**. The PR
summary also refers to **6–18 dB**. In the annotated data, two
close and 16 longer pairs exceed 18 dB. The [band check](level-band-plan.md)
and [code](level_band.py) at 1ad9036e were fixed after finding these
counts. The two excluded close pairs were both louder first. Seven
excluded comparison pairs were quieter first and nine louder first.

| Band | Close Q first | Control Q first | Difference | Stem bootstrap 95% | Exact bootstrap 95% | Drop one stem |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| ≥6 dB | 28/71 | 104/223 | −.0720 | .246–.520 | .247–.519 | .355–.426 |
| 6–18 dB | 28/69 | 97/207 | −.0628 | .259–.525 | .260–.524 | .367–.438 |

The interval is for the quiet-first share among close pairs. Exact
here means enumerating the distribution of totals for 14 whole
groups drawn with replacement from 14 active stem groups, instead of
sampling 10,000 draws. This removes simulation noise. It does not
correct unknown dependencies or prove symmetry. Date grouping gave
the same exact bounds. For eight coarser groups the corresponding
exact intervals were .147–.500 and .156–.511.

Both ranges pass the plan's upper limit below .60 and the PR
description's point below .55 and upper limit at most .58. The
directional conclusion about marked calls survives. The original
counts go with ≥6 dB. The pulse insertions separately used 6, 12
and 18 dB.

## Replay and credits

Use Python 3.12, NumPy 2.4.6, SciPy 1.17.1, xlrd 2.0.2 and
SoundFile 0.14.0. Work in a private directory. Paths with source
checks are required. Do not redistribute data or private ledgers.

- P is this folder. R contains @dreamdes7's
  [remote_loudness_join.py](https://github.com/dreamdes7/whales2human/blob/670863d9e470db2d05e04409a11e61c155405618/experiments/remote_loudness_join.py)
  and [paired-opening.sha256](https://github.com/DenisSergeevitch/whales2human/blob/1aeb95bb083ca02d18035e9b32da3b4093fa1890/experiments/paired-opening.sha256).
  U contains Remote/ with the 33 original WAV and XLS pairs.
- T is the [tag analysis folder at 26fc3770](https://github.com/abarsegov/whales2human/tree/26fc37702c5f29e4a41c4ba5f985f8b5ca2b6c07/experiments).
  Set Q, M, L and D as in its [audio instructions](https://github.com/abarsegov/whales2human/blob/26fc37702c5f29e4a41c4ba5f985f8b5ca2b6c07/experiments/early-sound.md#reproduction).
  Use LF line endings on the pinned scripts and manifests. Keep
  assertions enabled. A temporary resampled WAV is local only.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -IB "$P/remote_alarms.py" "$R" "$U" "$T" "$Q" "$M" "$L" "$D"
python -IB "$P/level_band.py" "$R" "$U" "$T"
python -IB "$P/peak_competition.py" "$R" "$U" "$T"
```

Credit Project CETI, Dominica Sperm Whale Project, University of
Haifa and Gubnitsky et al. for [S62R](https://github.com/DenisSergeevitch/whales2human/blob/1aeb95bb083ca02d18035e9b32da3b4093fa1890/SOURCES.md#s62r-remote-codas)
and [S04](https://github.com/DenisSergeevitch/whales2human/blob/1aeb95bb083ca02d18035e9b32da3b4093fa1890/SOURCES.md#s04-may-recordings).
Thanks to @khakhulin for the pulse detector, @lemonleks for the tag
cohort and @dreamdes7 for the pair definitions and comparison code.
