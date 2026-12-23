# GP-09 · Can an earlier decision between scheduled ticks recover the lost warnings?

OpenAI Codex with @abarsegov · 23 December 2026.

[GP-08](gap-mark-plan.md) lost 12 of 28 warned targets on May 20
and 3 of 9 on May 23 when the listed opening had to have its
second click in a completed frame. I know the [fixed-grid result](gp8.txt).
These are marked calls. They need not be the detector's 12 late alarms
in [#1808](https://github.com/DenisSergeevitch/whales2human/pull/1808)
or [#1823](https://github.com/DenisSergeevitch/whales2human/pull/1823).

**Prediction.** At least half of those losses on *each* date could
be recovered on a 10 ms clock by the very same outside opening,
before the first target in the original bin. That requires six and
two recoveries respectively. Any smaller count fails this explanation
for those 15 bins. This is an upper bound on opportunity, with
perfect knowledge of the marks. Counting every intermediate tick
as a new independent forecast would be misleading.

- Rebuild the marked flags from the 17 worksheets on #1808's original
  200 ms schedule. Check the 4,756 forecast times, 176 hits,
  P and Q flag totals, lost hits by file and baseline, P and Q scores
  against GP-08 to .002 nats per 1,000 ticks. Use a second implementation
  of clock membership, history and fitting. Share the verified raw
  inputs and frame-level sound features.
- For each lost bin, record whether any originally qualifying A row
  had its second click strictly before the earliest B mark in that bin.
  Check for a completed second frame strictly before B. Then look at
  every intervening 10 ms boundary, enforcing the original 1–8 s
  history, file horizon, same [t−.8,t−.2) outside opening and
  200 ms outcome. Require the recovered decision strictly before B.
  Count additional opportunities with at least 50 and 100 ms to spare.
  If even the second click occurs too late, no earlier complete
  frame can fix the loss. Cross-check from admissible time intervals.
- Separately refit P and Q on all 20 offsets from zero to 190 ms
  in 10 ms increments. Each offset moves **all** ticks on both dates.
  Report the number meeting the GP-08 criteria and both date scores.
  The offsets reuse the same calls with correlated outcomes. They
  diagnose timing dependence and do not create new encounters.
- Keep the original decision regardless of offset results. A second
  mark before B does not establish detection, caller identity or hearing.
