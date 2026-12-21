# Does the direction of a paired start predict the wearer's next entry?

21 December 2026 UTC. Exploratory. #1027 calls for a rival based on
a voice's own cycle and starting together. #866 and #1028 assessed
recent timing on a running clock. Here freeze a single prediction
after each wearer coda, never updating it with later nonwearer calls.
The question is whether the wearer's return shifts toward the other
onset, beyond knowing a paired start occurred. Its direction could
arise from a shared schedule without any interaction.

Prior analyses on these recordings, including our projection checks
on #929 and the prior co-onset restriction, are known. No outcome split
by lead sign or score of this prediction has been inspected. All dates
are reused. Train only on S19A dates through 2015-03-31. Evaluate on
later S19A dates and on the May 2018 S04 dates separately with identical
fitted coefficients. The seven S01 development dates end at that split.

## Risk and information

Use first_coda_end.py at 5520c2cd and the original 1,246 intervals,
clusters, censoring and duplicate rules of #929. T = preceding wearer
start, E its end. Issue at max(E,T+.5). Start the forecast only if
follow-up extends strictly past issue and issue is before T+8. Stop
at T+8 or the upstream event or censor, whichever comes first.
Censoring contributes exposure only. Target the next recorded wearer
start. The table-based eligibility and annotation boundaries are
retrospective. This is not guaranteed live coverage.

Paired means ≥1 nonwearer start in [T−.5,T+.5]. Include unfinished
calls as starts. For scoring use exactly one such mark. Define Δ as
that start minus T. Earlier other starts yield negative Δ. No
partner identity or hearing assumption. Use within-cluster previous
wearer starts for prior gaps and run history, all same-tag nonwearer
starts for the pairing classification and preceding counts.

## Frozen forecast

Use seconds. Fit a piecewise constant intensity on age from T. At
ages 0–8 use 32 quarter-second bins, extended flat outside (clamp
edge bins). Right-closed for events. Fit the whole training roster
including unpaired. Include 32 log rates, a 32-vector of additive
adjustments for a paired start and a proportional term for each of

* duration, log number of wearer clicks, log(1 + count of nonwearer
  starts from T−10 up to but excluding T−.5), flag for multiple paired
  starts and absolute closest co-onset difference divided by .5
  (zero without a pair),
* log(1+gap) for the previous two own onset intervals and indicators
  for each available, missing logs zero,
* previous own start paired, and both current and previous paired.

Use the total continuous-time negative log likelihood, plus .5 times
sum of squared coefficients (all, including rates) and 2 times sum of
squared first differences separately on each rate vector. Same model
for everyone. At test use the fitted intensity with age evaluated at

* s for the baseline, where s is time since T,
* s−Δ/2 for the primary midpoint forecast,
* s+Δ/2 for motion away and s−Δ for the full other clock.

Always integrate over the same observed time from issue through stop.
No phase information may change the observed risk set. Only the age
argument shifts. The midpoint predicts that a later companion start
pushes the next wearer entry later. Score event log rate minus
integrated rate, natural units per eligible held-out single-pair pause.

## Checks and decision

- Require ≥30 such pauses including ≥20 events in each test source
  and ≥5 dates pooled. Otherwise insufficient. Equal weight per
  pause within date, then equal dates. For a useful forecast require
  midpoint gain ≥.005 nat vs baseline, positive in each test source
  and after deleting each test date, and exceeding the reflected
  adjustment. Require a strict win over ≥95% of 999 circular shifts
  of Δ within each tag among test cases ordered by T (zero allowed,
  Python Random(1027), sorted tags). Leave all other features fixed.
  Control preserves shift distribution but breaks coupling with
  preceding gap and other history. A failure retires this fixed rule.
- Show both timing directions, individual dates, full other clock,
  paired-run vs isolated, date jackknife, and whether dropping
  2 March 2015 from fitting changes the pattern. Refit without
  the paired and run terms as a diagnostic only (keep duration,
  click count, earlier nonwearer count and prior gaps).
- Challenge on test rows with issue at least .25 s after the
  companion start. For the two test sources also show the number of
  pauses and events where the signed adjustment affects the event bin.
- Verify integer exposure lengths, history timing, counts by direct
  search, boundaries, fit gradients and independent log scoring
  split at shifted boundaries. Preserve failure and counterexamples.
  No inference of causal compensation, caller independence or
  information carried by co-onset order without external timing.
