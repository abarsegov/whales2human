# Do rapid detections survive a second device on the same whale?

21 December 2026 UTC. Exploratory measurement check before interpreting a negative
match on a second whale. No behavioral effects, transfer claims or tuning on the
highlighted case. Reuse #164's same-animal assignment, #507's corrected 6586 s
attachment difference on 248a/b (b later) and #300's rapid criterion. #507
deliberately discarded fast clicks. #300 already tested all offsets and reversals
across the archive. Here the question is directional recovery under a known clock
and its asymmetry. The second control 250b is absent from S300T.

1. Use unique finite click times with finite depth in the pinned Marques table
   (S300T / S429C). Add 6586 s to b. Use complete 60 s cells from the later
   first detection plus 60 s to the earlier last detection minus 60 s,
   across all phases. Drop the trailing fraction. This is a span, with possible
   gaps in detection. Never require a hit on the other device to enter.
2. First check the clocks on ordinary clicks. Find consecutive windows of
   nine clicks with all gaps in (0.2,2] seconds on both devices and all
   corresponding gaps within 2 ms. Require all nine offsets within 5 s.
   Count cells with at least one such match, and compare the corrected clock
   with the naive 2940 s gap between the first minute rows, on the same
   source cells. Require 30 or more corrected positive cells spanning at least
   three distinct elapsed hours, at least 5 times the naive count, both ways.
   This is a clock check, not a replication of #507's matching pipeline.
3. The unit of recovery is a cell containing the FIRST click of at least one
   sliding 20-click window with every gap at most 100 ms on the source.
   Use #300's tolerances in seconds. A hit needs one such window on the other
   device with each gap difference at most .002001, range of offsets at most
   .004001, and all times within 5.002001 s of the clock prediction. Compare
   against reversing the order of receiver gaps at their original starts, and
   against ±10, 20, 30, 40, 50 s displacements. These are descriptive controls,
   not independent draws. Check that a verbatim copy of every source sequence
   passes and that breaking a 20-click sequence in half prevents a hit.
4. Require at least ten source cells spanning at least three elapsed hours
   each way. Require at least half to hit each way and strictly more than
   twice the best displaced or reversed count. Report all denominators and
   the fraction with even a candidate receiver window within ±5.002001 s of a
   source start. If support fails, treat sensitivity as unresolved. If support
   passes and recovery fails, do not use absence to exclude rapid emission.
   If both pass this still cannot establish a distant receiver's sensitivity,
   caller, audibility or behavior. Report coverage with the depth condition
   removed as a diagnostic only. No significance tests on repeated cells.
5. Save the control first. Separate plan required before measuring overlap
   of cue bins from #906 with the rapid timing test in #300.
