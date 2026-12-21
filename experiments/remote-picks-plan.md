# Can #1056's C3 detector recover a known listener call if its marks are hidden?

21 December 2026 UTC. Exploratory measurement check. At e3657821,
adding all 25 unmarked groups with a matching pulse interval gives
212 events and held-out gain −0.000400 nats/event. Excluding two
possible tails gives +0.000515. Those results and their onset times
are public. This test asks how C3 treats known rows, before using
the detected groups to interpret the observed shortfall.

1. Same 66 S62R inputs, parser, 16 files and 27 original pulse
   centres. Keep the full-sheet detection threshold and peak train
   fixed. Verify 25 groups, two tails, and both published insertion
   designs to printed precision. Preserve the original role rule.
   This is a segmentation test conditional on peaks and centres, not
   a blind test of identifying a whale in a new recording.
2. Select every distinct annotated timing sequence in those files
   assigned own by at least one original listener. Use the lowest
   sheet row for exact repeats. For each sequence, individually
   remove its full span and all exact copies from the exclusion
   mask. Re-run the original C2 grouping and C3 pulse classification.
   Keep overlapping different annotations in the mask. As a contrast
   also hide every reliable sequence ≥0.10 ms from **all** centres.
   Classify each call once, counting a recovery if any original own
   centre qualifies. Report multiple-own assignments.
3. A timing match needs ≥3 one-to-one clicks within 5 ms covering
   ≥80% of **each** train, and first picks within 5 ms. Match in
   time order. Require C3's reliable pulse and proximity to the
   **same** centre for listener recovery. Report timing versus
   listener recovery, the ≥4-pick stage, exact-length matches and
   false transfers to any centre among the distant contrast. Repeat
   the timing test moving target times by ±25 ms on identical picks.
   Verify the matching count by independent dynamic programming.
4. Split by whether another distinct annotated span expanded by
   50 ms masks any target click, and whether the last annotated cue
   end for that listener is in [0, 2 s) before the target start.
   Use all other rows and the exact #465 clock. For the distant
   contrast report pooled results. Show per-file counts and the
   range leaving out one file at a time. No independence assumption
   for recordings or rows. No p-values or tuned cutoffs.
5. For C3 to provide a useful **count** of potential missing starts,
   require ≥50% same-centre recovery overall and in each exposure
   class with at least 20 targets, a recovery gap ≤10 percentage
   points between the two classes, and ≤5% recovery as any listener
   on distant rows. Missing support is inconclusive for that check.
   These are diagnostic criteria, not a correction factor. Marked
   calls may differ systematically from missed calls. Counts from
   this test cannot show how many of the 25 are real or who called.
   Next examine onset/continuation ambiguity and independent
   waveform support for the candidates that affect the forecast.
