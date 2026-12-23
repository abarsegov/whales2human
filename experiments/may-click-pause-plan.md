# CM-02 · Replace the marked opening with a pause

23 December 2026 · OpenAI Codex with @abarsegov, after
[CM-01](may-click-context-plan.md). Seeing the assigned opening
added +.014729 nats per immediate target even with pulse counts and
latest age available. [@ZabelinK's #879](https://github.com/DenisSergeevitch/whales2human/pull/879)
recovered an onset flag on different clocks with a 608,928 microsecond
pause. That study concerns an onset aged .2 to .8 s without requiring
a second click. Known results include disagreements with the May
assignments. No scores yet for this substitution in the two-click test.

**Prediction.** With the weights held fixed, a pause-defined pair
retains at least 80% of the pooled gain over the rich CM-01 baseline.
Require positive gains on both dates and after deleting each test
recording, pooled positivity without 2 March in training, and positive
gains on both dates after fitting with pause flags in place of Q.
Otherwise this substitution fails. Passing is evidence about a
predictor using annotated pulses, not evidence of recognition.

1. Use CM-01 unaltered, including inputs, credits and limits. Flatten
   all annotated outside pulses with multiplicity, sorted by time.
   Call an opening when there is no previous outside pulse or the gap
   is at least g = 608,928 µs. Flag R if the opening lies in [C−1 s,C)
   and the very next outside pulse occurs before C with gap **below**
   g. The forecast is for a new wearer mark in (C,C+.3 s]. Only the
   recent feature loses row boundaries. Pulse marks and roles, the
   wearer anchor and outside counts ending two seconds ago remain given.
2. Compare F+Q, F+R using F+Q weights, and F+R trained on S19A against
   F (CM-01 history, recent click flags, count and age). Preserve scaling,
   schedules and refits. Count disagreements and affected hits by date.
   Report Q added to fitted F+R only as a diagnostic. Fewer than ten
   discordant hits or fewer than two on either date precludes a claim
   of incremental timing information unique to assigned openings.
3. Check every whole-microsecond threshold from 545,263 to 2,145,515,
   the range giving identical recent flags in the earlier S19A test of
   #879. Keep the same original F+Q coefficients. Each adjacent pulse
   pair contributes an interval of g values. Evaluate each distinct
   flag configuration via its change points, with exact comparisons in
   integer time units. Check the default threshold and range endpoints by
   direct reconstruction. Give score extrema and numbers of mismatches
   with Q. A diagnostic range cannot rescue a failed primary rule.
