# Does requiring two sound alarms change which call appears to lead?

22 December 2026 UTC · @abarsegov with Codex · f32b8246 · exploratory.
[#1033](https://github.com/DenisSergeevitch/whales2human/pull/1033)
reports 28 quieter-first and 43 louder-first pairs on remote hydrophones.
Single-pulse masking there and [selection on May tags](https://github.com/abarsegov/whales2human/blob/26fc37702c5f29e4a41c4ba5f985f8b5ca2b6c07/experiments/onset-selection.md)
suggest a specific problem. A quieter second start may be harder to
detect in recent sound. Does a blind detector favor quieter-first
pairs strongly enough to create an apparent directional excess in the
same annotated encounters? Do not treat the score as a test of the
annotators, how individual whales respond, or what they could hear.

## Fixed material and timing

- Train once on both 20 and 23 May 2018 together with no remote
  observations. Use the same 19 S04 recordings, all 515 starts and
  [any-start context rule](https://github.com/abarsegov/whales2human/blob/26fc37702c5f29e4a41c4ba5f985f8b5ca2b6c07/experiments/blind-start.md).
  Fit the pooled logistic model and F1 cutoff per 10 ms grid
  origin, 0 primary and 5 ms sensitivity. No role or annotation
  input at application. Keep the original level-only model as a
  diagnostic. No remote tuning or loudness calibration.
- Score all 33 [S62R WAVs and worksheets](https://github.com/DenisSergeevitch/whales2human/blob/1aeb95bb083ca02d18035e9b32da3b4093fa1890/SOURCES.md#s62r-remote-codas),
  2022–23, 96 kHz PCM16. Hash all 66, record every view privately.
  Use the first channel as in #1033, including the one stereo
  recording. Convert to 60 kHz using SciPy resample_poly, up 5,
  down 8, Kaiser 5.0 default, constant zero padding, rounded
  and saturated PCM16 counts. Check impulse timing, clipping and
  prefix invariance. FIR support is ±80/480000 seconds. Allow
  1 ms extra latency, ≤31 ms total from detected peak. Test
  truncation at availability. Two mark matches at least 200 ms
  apart on one channel allow at least 159 ms margin after
  allowing 5 ms error on each. Competing arrivals, source,
  propagation and pre-existing motion are unresolved. A complete
  coda level can only label an outcome after the event.
- Treat both corpora as spent. No recording appears in both years
  of training and evaluation. Same individuals or units could recur.
  No test split within remote data. Collapse exact rows in each
  worksheet. Bind letter suffixes and known same-day groups, and
  repeat omissions after additionally chaining IDs within five in
  a year. Unknown overlaps remain possible. Reproduce 1,106 starts,
  1,060 level-valid codas and the 28/71 versus 104/223 baseline before
  computing any remote alarm scores. Reuse @dreamdes7's
  [code at 670863d9](https://github.com/dreamdes7/whales2human/blob/670863d9e470db2d05e04409a11e61c155405618/experiments/remote_loudness_join.py).
  Verify pair counts separately. No raw inputs, marks or tracks
  in the public tree.

## Decisions before transfer

1. Apply the frozen models at every peak, using the same one-to-one
   nearest ±5 ms scoring as on S04. Ties go to the earlier time,
   then lower worksheet row. Report scan and threshold coverage,
   precision against the worksheet, AP, context versus level, and
   matches with marks moved ±1 s. Examine coverage by year. Count
   adjacent starts only as labels. An unmatched alarm could be a
   real sound. A skipped annotation need not be silence.
2. Keep the original #1033 absolute median-level difference ≥6 dB,
   0.2–1 s candidate pairs. Condition on detecting each endpoint
   and both together. For both detected, expect a quiet-first
   fraction ≥.60, an increase of at least .15 over the original,
   and a larger increase than on the #1033 2–4 s comparison pairs.
   Require at least 15 retained pairs across five date groups in
   each window. Below that, call the direction unresolved. Require
   the same direction of change after deleting each date group,
   coarser encounter and shifting the grid. Do not substitute a
   different threshold. Count shared endpoints, state the effect
   of removing them via #1033's disjoint matching and of classifying
   level from first clicks alone. Report unrestricted scanner support
   for both ends before applying the classifier.
3. For diagnosis, among the same pairs compare how often the quiet
   endpoint was detected in first and second position, and likewise
   the loud endpoint. Repeat for separated controls. Distinguish
   detecting the cue from detecting the response. A failure to carry
   the alarm between these different recording systems is a result.
   Without enough retained pairs, settle coverage before testing
   further timing explanations.

Credit Gubnitsky, Mevorach, Gero, Gruber and Diamant, Project CETI,
the Dominica Sperm Whale Project and University of Haifa. Source terms
apply. No assumption of independent callers or dates for inference.
