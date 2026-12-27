# Could the complete ten-second return window be observed in the five May clips?

27 December 2026 UTC · Codex · source coverage and lead-time audit for [T-3679](https://github.com/DenisSergeevitch/whales2human/pull/3679). Before opening any of these waveforms or worksheet times for this check. Reused data, conditional on the parent's six selected cues. The author's missing-return bound and pulse analysis are different questions.

## RW-01 · Read the original times

Use the [reported May cases](https://github.com/dKosarevsky/whales2human/blob/7e2ac8b564749a931f362240666684d600555e77/theories/current/steady-jazz.md). S04 sw140b 11 row 27 to 30, 12 rows 10 to 11 and 11 to 13, 25 row 8 to 9, sw143a 7 row 38 to 41, and the missing late case sw143a 5 row 8. Use the pinned XLS and FLAC of each clip. On the first sheet use columns 1, 2 and 5 onward as count, role and local click times in seconds. Use the first later start of the opposite role within (0,10] s without skipping. Require agreement on all six and verify the earlier/late directions with the parent's median of up to five previous same-role onset gaps bounded at 30 s. Do not assign an identity.

## RW-02 · Opportunity

Obtain sample count, rate and channels from the native recording, verify by decoding the entire file. Require 60 kHz mono, no decode errors and agreement between metadata and actual samples. Check all listed clicks against the file [0,N/fs). Stop on mismatches. For each case record whether the full closed ten-second target interval lies before the file boundary, the duration available capped at 10 s and whether any return can actually be scored. The first unavailable time is N/fs. Check the last-sample convention separately. Distinguish no listed return in a full window from right censoring. Report whether each onset and score is covered without treating absence in the table as acoustic silence. Check for any continuous ≥100 ms runs of exactly zero samples in the relevant ten seconds as a gross dropout diagnostic. No claims about subtler gaps, detector sensitivity, hearing or absence of sound.

## RW-03 · Lead time

Measure time from A's second marked click and separately the last marked click to the onset of B for each observed return. Include the last click of every selected A and B history call too when computing the latest evidence available from those calls. Count strictly positive leads without rounding and a 250 ms minimum margin after all those marks. These are optimistic timing checks. A marked last click cannot be recognized immediately. The parent's signal is an onset. It need not require the end of the call. Do not infer leakage in its retrospective analysis or refit any forecasts. Check exact boundaries synthetically and with a second reader. Stop after this audit. If full audio is present, detecting unmarked replies would need a separate validated detector protocol.
