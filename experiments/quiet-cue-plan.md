# After 301 ms without another click, is the cue over?

22 December 2026 UTC · @abarsegov with Codex · 4e836d0f.
Follow-up to the [timer audit](end-availability.md) on the exact
same 3,682 complete cue entries from #1085. The 300 ms disagreement
margin and aggregate duration counts are known. No listener outcomes
in this analysis. The owner retains the start association test.

## One decision per qualifying pause

For each annotated click in each cue, wait 301 ms. If no further
click assigned to that cue has appeared **through** the decision,
forecast whether another click of the same cue will follow. Include
each terminal click. Multiple pauses per cue are possible. Use
absolute times rounded to the nearest microsecond before differences.
The extra millisecond puts a quiet cue outside the parent's inclusive
300 ms condition. Try 151 and 401 ms separately as sensitivity
checks. Require agreement with the count of strictly longer gaps
plus the number of cues. Verify that erasing future clicks leaves
features and enrollment unchanged for each issued pause.

This is conditional on knowing which cue the marks belong to,
including its annotated onset and complete-coda selection. A row
ending the annotation supplies a **negative label by definition**.
Distant calls, missed marks, false boundaries and cut recordings
cannot be detected this way. Actual listener receipt and reaction
are unknown. No claim about what a whale knows. Existing grouping,
private inventory, attribution and caveats in the earlier audit apply.

## Prediction

Hold out each date with all views and roles. No listener risk-row
weight in fitting. Use a small table estimating the chance of another
click. For the global estimate on training pauses use (positives+1) /
(n+2). Each subtable uses (positives + 10 × parent probability) /
(n+10). All information in the parent probability also excludes
the entire evaluation date.

- Compare an always-over timer (zero), global prevalence and tables
  using only elapsed time since cue onset, measured in completed
  200 ms bins at decision, top bin ≥1.6 s.
- Add the number of clicks already observed, top bin ≥9, within
  elapsed bins. Then also add most recent gap in completed 100 ms bins
  (≥600 ms together, separate code for no preceding gap).
- Include a fixed rule predicting continuation only before three
  observed clicks. This checks for a minimum-count convention.
- Report pooled errors and date-average Brier errors. Require the
  count table to beat elapsed time by ≥.005 with ≥10/16 winning
  dates and a positive gain after dropping each scored date.
  Use the same standard for the gap table over the count table.
  Check transfer from all S19A dates to the two S04 dates.
  A reduction must also survive restricting scored pauses to those
  after ≥3 clicks before attributing it to more than early
  segmentation. Show false ends and false continuations at .5.
- As a descriptive transport check, take **only** the 27,393 early
  comparison rows from the first audit. Replay the 301 ms forecast
  at the last seen mark plus 301 ms when that much time has elapsed.
  Use that prediction until another click arrives. Preserve the
  timer-active label at gaps ≤300 ms and use timer-over in the
  submillisecond interval. Count disagreements with the parent's
  300 ms label. The decision can get stale, this is a different
  distribution and weighting from the training task. Separately
  report errors after three observed marks. No association tests,
  significance tests or new data.

## Guard correction before fitting

The initial run at 063340a1 stopped before the first forecast.
Five S19A entries had ties after rounding to microseconds. Preserve
the number of annotated clicks. A pause can start only after the
last click at that tick. Report a sensitivity training and scoring
without the 39 entries having any unrounded interval ≤1 ms. This is
an annotation-quality check, independent of the continuation label.
