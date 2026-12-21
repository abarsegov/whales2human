# Do the disputed calls appear inside public audio crops?

21 December 2026 UTC · exploratory check for #1050 after the
119b/119a correspondence. The known ordered S07 run, the earlier
#465 coverage audit and #1050's duration search motivate searching
also at arbitrary positions. None of the linked S19A line numbers
falls in the known 218-call run. No use of pulse measurements or
role labels to locate events.

1. Verify 1,501 S07 WAV hashes against the LFS object hashes from
   orrp/DSWP revision a2e5d6dd02fc60343e1288c33314e14e8b7aa5be.
   Search all 14 unique original records plus the four alternative
   receiver records from the earlier two checks. No tuning. On
   each channel use fourth-order Butterworth forward and backward
   2 kHz to min(30 kHz, .45 fs) filtering, squared pressure, peaks
   above 100 times median (positive power required), retaining
   peaks spaced at least .5 ms. For each possible first peak
   seek a peak within ±1 ms of each subsequent expected click
   relative to the first. Also show a tight ±.25 ms screen.
   On stereo files report single-channel opportunities but require
   both channels within 2 ms of each other at the start for support.
   Count mono separately. Compare reversed and one-gap right-rotated
   patterns under identical placement rules. Also check the
   expected crop length (span + 1 s within two samples) and first
   click near .5 s (±2 ms).
2. Reconstruct the known ordered correspondence with S19A lines
   2–219 and S07 1204–1422 except 1390. Use REC order, then
   wearer role number and line within REC. Check every duration.
   Recount positive recovery for all calls with ≥5 clicks and
   minimum gap ≥15 ms in their mapped files. Require ≥80% recovery
   on stereo under the 1 ms rule to interpret a negative as
   meaningful on that recording format. Verify matches by direct
   peak distances on the mapped positives and any candidate.
3. Show any full forward placement and the negative controls.
   Further investigate only candidates with ≥5 clicks, unique
   forward placement across clips, no matching control on the
   same clip, a stereo tight pass and the expected margins.
   Do not count a match as identity or a missing match as silence.
   A different source, alignment, variable signal-to-noise,
   cropped endpoints or unmarked overlaps can defeat the search.
   Keep missing coverage distinct from a failed physiological test.
