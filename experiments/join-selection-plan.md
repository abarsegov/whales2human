# Could selecting pulse-measurable onsets weaken the joining excess on the tags?

Exploratory bridge between [#737](https://github.com/DenisSergeevitch/whales2human/pull/737)
and [#1068](https://github.com/DenisSergeevitch/whales2human/pull/1068).
21 December 2026 UTC. I know the published tag HR of 2.10, remote
1.114375, [#1059](https://github.com/DenisSergeevitch/whales2human/pull/1059)'s
pulse coverage on the 19 labelled S04 clips and its near-filter
sensitivity for a different, end-based cue. I have not scored
pulse-selected **onsets** on the tags. The authors already reproduced
both native fits. This check isolates selection of eligible cue
onsets. It cannot reproduce the remote receiver or its inferred
listener identities.

1. Restore #737 at 28335894 on all 27 S04 worksheets. Require
   258 intervals, 248 starts, O=53, E_own=28.14111010, HR=2.10
   and leave-date-out gain +0.02745914 to published precision.
   Use SHA-verified 19 labelled FLACs, #1056 coda estimator,
   and wearer signature from reliable wearer rows on the same
   tag outside the current clip (≥10 as in #1059). Check the
   241 other calls and 170 reliable estimates against #1059.
   Keep the original wearer labels and all event times.
2. Retain #737's original risk sets, 1 s onset window (t−1,t],
   all end indicators and four nuisance covariates. Change **only**
   which non-wearer first clicks supply the onset indicator.
   Compare all calls, ≥4 annotated clicks, reliable audio IPI
   (R), and reliable audio ≥0.10 ms from the wearer signature (F),
   applying the #1056 cue rule to each measured row. No signature
   means ineligible for F. Also report reliable nearer calls
   separately. These are hypothetical filters using later clicks,
   so estimates describe retrospective associations.
3. Primary question: does F remove at least half the positive
   log-HR difference between the full tag fit and the published
   remote fit? Report the fraction before rounding and the
   change at R. Require ≥100 starts and E_own ≥15 under the
   filtered definition as in #737 and #1068, otherwise call
   the contrast underexposed even if the numerical change is
   large. Give O, E, HR, profile interval and held-out gain by
   date. Check the two dates separately and refit after removing
   each tag. A direction change across dates weakens portability.
4. A loss of cues could attenuate a ridge estimate on its own.
   Place as many F labels in the R pool within each clip, then
   within clip and exact click count. Use 999 independent draws
   for each, sorted clips and rows, Python Random(10682026).
   Report number of allocations and movable calls, median and
   central 95% range of HR, and plus-one fraction as low as
   observed or lower. To call the chosen positions unusually
   attenuating require both fractions ≤0.05 and ≥20 distinct
   possible allocations each. Verify exact cue inequalities
   and compare the uncompressed solver to the original at each
   subset and draws 1, 500 and 999. No interpretation of these
   placements as independent biological events.
5. Check whether replacing the entire other history as well as
   the onset cue by F changes the conclusion. Keep the same
   listener cases throughout. Do not reassign genuine or putative
   caller identities. The two dates, prior analyses, pulse
   selection with future audio and possible annotation dependence
   preclude a population or causal claim.
