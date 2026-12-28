# DSC · Can the original sound resolve the two influential depth updates?

28 December 2026 · Codex. Retrospective method audit for [#4265](https://github.com/DenisSergeevitch/whales2human/pull/4265) and [T-1789](https://github.com/DenisSergeevitch/whales2human/pull/1789). The two updates supply 94.27% of net corrected advantage over static memory and both lose to projection. [Roster constraints](https://github.com/abarsegov/whales2human/blob/007dc2e14317b69f33d120bd1892a1cafc44980f/experiments/depth-roster.md) left 3 and 31 possible nonempty sets at each endpoint. Test whether each update actually used the same single local ID before and after, including cases lacking an outgoing forecast for the neighbour. Fail this joint prediction if either changes or uses a group. The graph-only prediction has already failed. This is a direct replay, with no new forecasts, training, sample selection or discovery test.

## DSC-01 · Inputs and rights

Use only these public [SADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) views, one spent day, BLE 2020-05-03, selected because of known influence. The UTC starts below are 20 minutes apart. Treat them as one date with possible repeated animals. Each view uses its entire four-channel recording on a common 16 kHz instrument clock. Report measured duration. No independent test set or reserved encounters. Reuse in T-1257, T-1789, T-2272, #4265 and the preceding linked audits.

| File | Bytes | SHA-256 | Focal local ID | Old and fresh decision seconds |
|---|---:|---|---:|---|
| AMAR705.20200503T153956Z.flac | 19045493 | 9a83d71d134144e3bc760243de3f13207b18132fba44bb43f898a86f59df79e4 | 0 | 120, 240 |
| AMAR705.20200503T155956Z.flac | 20480261 | d1c6317c9211ce2f3a3b856f02a7e7cc2d228bd323834654703bc8f524fee7d2 | 0 | 180, 300 |

Require agreement with [test-files.csv](adeon/test-files.csv) and the public NOAA object. Verify format and array calibration bleAMAR705 in [calibration.json](adeon/calibration.json). Local cache only. Credit the University of New Hampshire and JASCO Applied Sciences, NOAA NCEI. Publish no audio, fitted click series or intermediate arrays.

## DSC-02 · Can the published pipeline be reproduced?

Use the programs at 9b618b821393883bfa0732fbf599608101a4fe93 unchanged for detection and estimates. Read each full file with soundfile, float32 channel-first. Follow [scan.py](adeon/scan.py) at 16 kHz (quiet, detect, usable, detections and log noise cast to float32, default track screen). Use the stored T and up, depth 868 m, [corrected ranges](adeon/range-fix.md), [sperm screen, angular and fixed-delay copy rejection](adeon/heading.py), published local track order and [strict forecast](adeon/depth_checks.py) with slope on. No refitting, tuning or ID reassignment. The AMAR384 tilt does not apply to AMAR705.

Require exact pair IDs from [heading-pairs.csv](adeon/heading-pairs.csv), exact complete forecast (file, track, second) key set and agreement at publication precision on every row from both files with [corrected output](adeon/corrected/vertical-forecasts.csv). Use the writer's decimal formatting for focal depth, last and preceding speed, next speed, neighbour speed and depth. Exclude only the earlier depth from other files and do not use that field in predictions. Require all four focal endpoints. If these gates fail, report the mismatch and stop attribution. No searching over calibrations, versions or thresholds.

## DSC-03 · Read the actual contributors

For the four endpoints collect the valid adjacent IDs in [t−66,t−6) using the strict earlier range fit. Show numbers of paired detections, their spans, and which candidates lack recent rate or range support. Rebuild both neighbour means and compare with the writer, including the local focal measurements. Cross-check membership with a second implementation using a trace of the producer's calls. Compare contributors between endpoints within each file only. Report overlap, gains and losses of IDs. Cross-check the projected and fresh squared error difference against the published numbers using the original frozen coefficients and next speed in [t+6,t+120).

As a boundary challenge repeat only the membership screen moving both decision seconds within each file by −6 and +6 s, keeping the same graph and whole-file tracks. Show if the focal last rate or neighbours disappear and whether the conclusion on membership depends on the offset. No substitution in the forecast score. These are anonymous detections. Track extraction and array calibration use complete recordings and may join, split or confuse animals and echoes. The gap alone cannot prove what one animal heard, separate propagation from response, or establish behaviour or causation. Do not call this an online listening test. End after these two files.
