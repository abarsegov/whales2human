# Is the flagged rapid train distinguishable on the second tag?

21 December 2026 UTC. Exploratory measurement audit after d17b5b20 and
e4a4bffd, following the pressure analysis in #906. The rapid rule often
passes reversed timing on one whale and can miss sequences. Even a success
cannot identify transmission. No new score, reclassification or outcome test.

- Rebuild #906 at f93ef45, retain all 455 decisions on 19-8. Link by
  row identity and time within S160W, not by matching numeric indices to
  positions. Compare to #300 at 4a8d5b6 using its original eligibility,
  combined plot, 3 s gaps, no shift and the earlier completed cue. Flag
  cases #300 already covered. The primary group is **previously unscreened**
  #906 decisions with a positive feeding flag. Report overlap separately.
- On S300T, use the validated #300 clocks for 255b/c (+2 s on both).
  Use exactly the rapid screen and controls of d17b5b20 on the full earlier
  minute, start inclusive and end exclusive. Count the flags with rapid
  source windows, any close candidate, forward hit, reversed hit and all
  ten displacements. Split including zeros, device direction and prior
  coverage. Report the uncorrected origins and ±5 s cue bin padding for
  sensitivity. Do not use padded displacement counts as prospective features.
- Ask whether the receiver itself had a feeding flag. Check every B minute
  intersecting the original A bin widened by 7 s on both sides to include
  the window duration plus search margin. Require complete finite B flags
  for a known classification, otherwise unknown. This is a local diagnostic,
  not excluding third parties, incomplete labels or independent feeding.
- Evidence worth a new arrival check requires at least 10 new marked
  forward hits, more than twice the largest reversed or displaced count
  overall among new marked cases, plus at least 3 new marked forward hits
  without a local B flag that also fail the reversed test, spanning both
  directions. Check these conditions on the fitted clocks. Report overlap
  with reverse and counts without a B flag even on failure. All descriptive,
  with shared hours, whales and repeated detections. Distinguish generic
  order compatibility from receiver-specific evidence.
- Show #906 B row 41877 and its donor as a locator only, since this minute
  was selected using movement after the forecast. Report its #300 position
  and inclusion, available rapid windows and flags under each clock.
  Do not treat it as a held-out observation.
