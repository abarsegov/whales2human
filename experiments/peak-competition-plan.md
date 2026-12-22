# Can the leading call win the peak competition?

22 December 2026 UTC · @abarsegov with Codex · a92bc67e. After seeing
the [transfer](remote-alarms-plan.md), test why fewer quieter second
starts had a candidate peak. On the primary scan 26/28 quiet first
and 25/43 quiet second starts matched, on the shifted scan 27/28
and 31/43. This diagnostic addresses the **peak scan** alone.

Use the same 33 files, conversion, input ledger and #1033 marked
pairs. Reconstruct the grid locally at every target, including ties,
full threshold and 50 ms competition. Verify the original counts.
If several marks can claim a peak, reproduce the earlier one-to-one
assignment and report ambiguity separately. Counts are pair-specific.
Use both scan origins and the same 2–4 s controls.

1. For each quiet second mark, ask whether a later click in the
   louder first coda blocks the scanner from retaining a peak at
   that quiet mark. In the peak competition only, ignore samples
   within ±3 ms of interior marks of that earlier call, protecting
   every sample within ±5 ms of the quiet start. Keep the original
   derivative samples, grid, threshold and background untouched.
   Retain initial hits. Count missed marks now matched. Also show
   ±1 and ±5 ms suppression. Shift the earlier interior marks
   by −100, −50, +50 and +100 ms as controls, within the same
   pair. Repeat for loud second starts and separate non-overlaps.
2. Bound recoverability. First drop all competitors outside the
   intersection of the target and grid tolerances, retaining the
   threshold. Separately drop the threshold only. Finally lift
   both. Report rescues and how often the earlier call has a
   marked interior click within the protected 5 ms. Direct arrival
   and the cause of a sample are unresolved.
3. To account for most of the order difference, require the
   ±3 ms intervention to close at least half of the quiet support
   gap on **each** grid, recovering more than every shifted control,
   and to leave a positive rescue advantage over the mean of shifts
   when omitting any one date group. Compare separated pairs before
   and after, disjoint close pairs, and omissions of the only 2022
   file and the file with saturated samples. Show any remaining
   deficit. The contrast is descriptive with reused dates and
   endpoints. It cannot verify distinct animals or corrected sound.
   This deliberately uses supplied marks, even later marks, to audit
   the detector. No forward forecast is attempted.
