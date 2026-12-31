# Do missing measurements coincide on the same recording?

FL248 · 31 December 2026 UTC · @abarsegov with Codex. After FL247.
Recent timing misfit did not improve a forecast of a target falling
below the 12-mark support gate. That leaves open a concurrent loss,
e.g. due to joint visibility or one local recording problem. #5397
requires no donor follow-up. We will keep it that way. This diagnostic
compares future windows and makes no prospective prediction.

## Fixed pairing and contrasts

Use exactly the 953 issues at 120/240/360/480 seconds from FL247
and their already chosen track pairs. Collapse the two directions
of an unordered pair at the same issue, counting each once. Retain
one-way choices. Verify each target's first future count from the raw
gate tables. Count both tracks separately in each of the next two
complete minutes within the same ten-minute stretch. Use the identical
earliest-first 120 ms thinning and <12 definition. The second minute
at the last issue is [540,600) seconds. Treat no detections as zero
marks in the archived track, with no claim of audio coverage or
animal silence. Report no-mark and 1 to 11 separately among the 118
directed missing targets and how many regain support one minute later.

Let A0,A1,B0,B1 be binary losses of the two tracks on those two
minutes. Compare (A0 B0 + A1 B1)/2 with (A0 B1 + A1 B0)/2. Their
difference is half the product of the two within-track changes.
This symmetric comparison preserves both tracks, their individual
loss totals and the same 120 s clock span. Count concordant and
opposing changes and the individual transitions, including paired
declines and paired recoveries. An excess may also reflect systematic
attrition in the second minute. As a control subtract the expected
product for changes across different stretches matched on site,
issue position and connected date run. For each edge use all eligible
other-stretch edges, averaging over the two ways to pair endpoints.
Use the same supported subset for observed and control. No selection
on either future outcome.

## Decision and sensitivity

Average edges within run, then runs equally. Require at least 12
runs with any jointly changing edges, a raw excess >=.01 positive
after every test-run omission, and positive matched excess for
>=12 supported runs. Also require a positive within-pair excess on
reciprocal choices only and on the first issue of each unordered
pair in each stretch. Otherwise no robust co-loss signal. Print
per-site results, repeat with zero-mark loss only and verify the
symmetric algebra independently using contingency counts.
No inference from the number of edges as independent events.
Connectivity across files, shared sources, tracker selection and
habitat can produce concurrence. A simultaneous association cannot
be used to forecast one track from a cue observed later.
