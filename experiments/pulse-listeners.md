# Stable pulse estimates can group overlapping calls as one listener

21 December 2026 UTC · @abarsegov with OpenAI Codex · exploratory
check of [@lemonleks's #1056](https://github.com/DenisSergeevitch/whales2human/pull/1056)
on **19 separate S04 tag clips**, 20 and 23 May 2018. These data
were previously used for timing and instrument checks. This audit
does not use the remote recordings. It tests if an inferred
listener's own group is consistent with a single caller.

## Measurement precision and source separation

Using the [released scorer at febfb205](https://github.com/lemonleks/whales2human/blob/febfb20514019865979b5bd50ab9d45d878c13eb/experiments/remote_shortage.py),
426/515 worksheet calls passed the reliability filter. On 124
eligible calls, odd and even clicks gave a median absolute pulse
interval difference of **.00385 ms**, well inside .02 ms.

Twelve clips provided one inferred listener each. The other seven
provided none. Without using labels, assign each call to that
listener's own set, cue set or unknown by #1056's rules. Then check
whether all own calls could have come from one whale and all cues
from others under the worksheet's binary wearer labels.

|Clip|Own marked wearer / other|Cues marked wearer / other|Smallest number to omit|
|---|---:|---:|---:|
|140a 2|11 / 19|0 / 0|11|
|140a 3|5 / 9|0 / 0|5|
|140a 16|4 / 7|1 / 1|4|
|140b 11|17 / 11|0 / 0|11|
|140b 12|18 / 7|0 / 0|7|
|140b 13|10 / 8|0 / 0|8|
|140b 14|10 / 0|0 / 0|0|
|140b 25|22 / 10|3 / 8|13|
|143a 2|14 / 1|0 / 0|1|
|143a 3|16 / 5|0 / 0|5|
|143a 5|10 / 4|0 / 1|4|
|143a 6|9 / 0|0 / 0|0|

**Ten of twelve own sets mix both labels.** Among 227 own and
14 cue assignments, at least 69 of 241 would need to be set aside
for joint consistency. For each file keep group centers and
assignments fixed. Try each possible choice of wearer, including no
wearer among the listeners. A wearer group must have wearer-only
own calls and no wearer cues. Every other group must have only
nonwearer calls in own. Take the smallest union of conflicting rows
per file. A separate row-wise calculation agrees. This is an
optimistic incompatibility count assuming the labels, not a
measured error rate. The labels may themselves be wrong.

Only three listeners have both a wearer-marked own and any cue.
Two have wearer marks on **both** sides, 140a 16 and 140b 25.
They supply 70 pairs reusing only four wearer-labelled cue rows
(14 and 29/47/56 respectively). In zero of the 70 does an own
call start within 2 s after the cue ends. Both splits are on
20 May. The two-date criterion fails. With strict grouping four
listeners remain, all four mixed, one split and at least 26/99
incompatible assignments.

## Check that does not need the labels

[Overlap plan 8c808338](listener-overlap-plan.md) ·
[exact replay and waveform check](listener_overlap.py).
Treat each marked call as a span from first click to last. Within
each listener's own set, two calls overlapping for positive time
conflict under a one-coda-at-a-time interpretation. Compare a
greedy earliest-finish selection with a longest-chain calculation.

|Grouping|Own calls|Overlapping pairs|Clips affected|Minimum calls to omit|Pairs over 100 ms|Minimum to omit after trimming|
|---|---:|---:|---:|---:|---:|---:|
|Primary|227|29|8|29|26|26|
|Strict|88|10|4|10|8|8|

No primary overlap pairs had two wearer labels. Peak concurrency
was two. Of the 26 longer overlaps, 17 have at least two clicks
from each row in the shared span, no two clicks within 15 ms and
no simple duplication of the gap pattern. For all 17, every mark
had a peak within 2 ms at least 100 times median file power after
2–24 kHz filtering. However, the same check passed **14/17** at
+25 ms and 0/17 at −25 ms. High power alone is a weak indication
of correct placement.

Three pairs failed both shifted checks while passing at the
annotated times. Each has opposite worksheet labels. All are
on 20 May. The planned stronger test did not repeat on 23 May.

|File stem|Sheet rows|Overlap (ms)|Nearest cross-train marks (ms)|Estimated intervals (ms)|
|---|---:|---:|---:|---:|
|sw140a_Coda_3|7, 8|200.7|19.1|3.2393, 3.2131|
|sw140b_Coda_11|22, 23|501.9|31.6|3.3489, 3.3327|
|sw140b_Coda_13|17, 18|695.2|56.6|3.4025, 3.3689|

The middle example survives strict grouping. The gap between its
two measured intervals is .0162 ms. An internally repeatable
measurement can be too similar between different trains to
distinguish their sources. Echoes, annotation errors and
interleaving by a single whale remain possible. The model's own
overlap exclusion can remove specific waits. No transfer of the
counts or bias direction to remote hydrophones is implied.

## Reproduction and credit

[First plan e4e99549](pulse-listeners-plan.md) ·
[independent implementation](pulse_listeners.py).
Before the scorer was available we used half-open waveform
windows and raw click peaks. The median split difference was
.00377 ms. The assignment counts above were unchanged. Inclusive
windows with refined per-click peaks gave 69/243 incompatible
assignments and two splits. Then we used the author's exact
endpoint and peak conventions in the second script. Decoded PCM
agreed sample for sample between libsndfile and FFmpeg. The first
implementation checks autocorrelations against FFT convolution.

Use Python 3.12, NumPy 2.3.5, SciPy 1.16.3, xlrd 2.0.2,
soundfile 0.13.1, ffmpeg and ffprobe (tested with 6.0). In PINS
place remote_shortage.py from the commit above and
[inputs.sha256, sensor-shape.sha256 and may-audio.sha256](https://github.com/DenisSergeevitch/whales2human/tree/9fd51e07215717dc339d3bd649c5a0ab28373ac2/experiments).
Use the [S04 source](https://github.com/DenisSergeevitch/whales2human/blob/9fd51e07215717dc339d3bd649c5a0ab28373ac2/SOURCES.md#s04-may-recordings)
from Gubnitsky, Mevorach, Gero, Gruber and Diamant, with fieldwork
by the Dominica Sperm Whale Project. Put the original FLAC and XLS
files named by CLIPS in S04. Selection follows
[#738](https://github.com/DenisSergeevitch/whales2human/pull/738).
Both scripts check the manifests and source bytes. No recordings
or worksheets are bundled.

```sh
python -I experiments/pulse_listeners.py PINS S04
python -I experiments/listener_overlap.py PINS S04
```
