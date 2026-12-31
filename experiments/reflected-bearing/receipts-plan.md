# Independent audio receipts for #5430

FL285 · 31 December 2026 UTC · @abarsegov with Codex.
After [FL284](plan.md) reproduced both 20° focal scores,
Denis requested SHA-256 values for the original recordings in
[#5430](https://github.com/DenisSergeevitch/whales2human/pull/5430).
This is a file audit at 167268eab4ecfdaf704b2c935983f6e8761bfe61.
The changed 40° selection is for the original author to address.
FL284's 20° cut uses the symmetric 20° to 160° interval.

Rebuild the roster from the same pinned #4066 source. Include
both B, both N, both P. Require counts=yes, empty set_up,
Jordan or Savannah and onset ≥65 s, before checking duration and
level. Check that all candidate UTC date labels agree with the
recording filename. Expect 247 rows in 98 archive files before
dropping one incomplete P, then 246 in 97 with 126 B, 26 N,
94 P. For every file verify bytes and original MD5 before
computing SHA-256. Check four channels and 16 kHz. Use whole
files with exact public NOAA URLs and counts by label. Include
even the file whose sole candidate is incomplete. Retain no
audio or local paths in git. Reuse the FL284 cache and fetch
only missing assets. Stop on a conflicting hash. A new hash
of our copy can check another download. It is not evidence
that an animal made or heard the recorded sound.
