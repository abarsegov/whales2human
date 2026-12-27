# How quickly does an unavailable wearer label affect the fixed comparison?

27 December 2026 · @abarsegov with Codex. Exploratory timing audit of
the [T-737 part of #4040](https://github.com/DenisSergeevitch/whales2human/pull/4040)
by @rocketmandrey at 40a2287c0. The results at zero and one second,
the four expired-event exclusions, hidden-start breakdown and coverage
tests are already public. We ask about the interior of this interval.
No revision to the separate T-3175 analysis.

## Keep the question narrow

This is a diagnostic of the competing waits, conditional on an
annotated wearer start. Hold the parent's one-second anchors, feature
times, survivor fits and 1,304 targets fixed. Vary only which competing
waits can still be open. The restart cue uses all marked voices.
We cannot identify a partner from it or measure an actual annotation
delay. This is not an end-to-end forecast with shorter delays.

- **JLT-01.** Use the parent's S19A and S01 files, source checks and
  K versus K+P models. Recompute the delayed panel, survivor fits and
  the 50,595 hidden-start and 5,450 continuation-only rivals. Check
  the 1,304 target scores at the two ends and the two restoration
  controls against the original output to 1e-7 nats per start.
  Stop on disagreement. All subsequent changes are scoring only.
- **JLT-02.** Predict that the average gain remains strictly positive
  for every roster delay up to and including 250 ms, a quarter of the
  diagnostic interval chosen here. Reject at any nonpositive value.
  For a wait anchored at v with comparison time t, its next B mark u
  disqualifies it iff u < t − delay. Thus an expired wait re-enters
  at delay t − u, using the **earliest** B mark after v. Score all
  distinct entry times on [0,1] s, grouping exact integer ties.
  Report first failure, return(s) to positive and lasting failure
  if any. Do not assume monotonicity. Give gains and added counts
  at 0, 50, 100, 200, 250, 500, 750 and 1,000 ms. Verify by separately
  checking known B history and normalizing the logits directly at
  each grid value and on both sides of the first and last transitions.
- **JLT-03.** Repeat with flagged coverage removed using the parent's
  UNCERTAIN field on targets and alternatives, with waits over 2 s
  only, with each grouped test fold omitted separately, and with all
  grouped folds given equal weight. Keep the fits fixed. Also split
  added rivals by the parent's hidden-start vs continuation-only flag.
  Report disagreements with the quarter-second verdict, then stop.
  If absence of a transition makes a crossing undefined, report it.
  Flag gains within 1e-10 nats of zero as numerically unresolved.

Use the exact parent grouped folds and keep tag views together.
Dates and encounters are reused. Candidate waits recur and the listed
times may be rounded. Millisecond sensitivity is descriptive and
cannot certify a hardware tolerance, coverage, date independence,
source identity, hearing, responsiveness or the value of using
additional earlier labels in a newly trained forecast.
