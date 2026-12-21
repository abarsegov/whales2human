# Can intermittent access to a common schedule mimic the restart pattern?

21 December 2026 UTC. Exploratory simulation prompted by #929 at
22973fa5. Its pure foresight example gets the catch-up fraction right
but makes the shortage and excess far too large. Its authors flag
dilution as untested. Test one explicit version. The observed targets
are already known. Only synthetic settings and outcomes are generated.
No empirical support for access to another whale's plans is assumed.

## World

Follow catch_up_rivals.py. Four artificial tag-dates, 60 bouts of 8
wearer codas each. Duration .75 s, pause G = 1 s + exponential with
mean 3 s, rounded to ms. Same initial time, final unused gap and
40 s separation as upstream. No response to other codas. Draw all
wearer times independently of the caller before choosing its times.
On each of the seven within-bout opportunities:

- With probability .8 try one .4 s other coda. An independent
  indicator with probability p chooses shared versus independent
  schedule. In the shared case use G, otherwise an independent
  draw G' with the same law. Set the other end to E plus the selected
  gap minus a discrete uniform 2000–4000 ms. Keep it only if after E.
  E is the end of the current wearer coda. Allow spillover into later
  gaps, as a caller without shared information cannot see them.
- Generate full draws even when unused. Common random numbers over p
  within a seed. Confirm identical wearer times. p=0 still permits a
  response by the other whale to E. Neither whale is required to see
  a future event. This is one mathematical joint timing model.

## Calibration and test

- Keep #929's original interval build, same-tag age risk sets, unit
  ridge on all slopes, four timing bands, five adjustment terms,
  16-bin descriptive profile, and C from expected counts with band
  coefficients suppressed. Only use the profile for validation.
- With seeds 2001–2008, sweep p = 0, .10, .25, .50, 1. Match
  **only** the mean log HR for .25–2 s to log(.791865), by linear
  interpolation across the first downward bracket. Require p=0
  and p=1 to bracket it or stop. Show the full calibration path.
- With p fixed, use seeds 3001–3016, no further tuning. For every
  HR report geometric mean and across-run range. Count C ≥ .5, its
  denominator failures and median where defined. Call a coarse
  reproduction only if early and 2–4 s geometric mean HRs are both
  within a multiplicative 1.10 of .791865 and 1.259970 and at least
  12 of 16 runs have C ≥ .5. Also show the fraction satisfying the
  joint point criteria in individual runs.
- Challenge it with withheld details. To reproduce the late shape,
  require **all four** geometric mean HRs for successive half-seconds
  from 2 through 4 s within a factor 1.10 of .991965, 1.083315,
  1.545984 and 1.736509 respectively. Look separately at the first
  .25 s and 4–8 s (1.166558, 1.360090) and the fraction of events in
  each timing band relative to 38/121/287/64 of 1,193. Even a match
  leaves the mechanisms observationally ambiguous. These tolerances
  describe numerical similarity and do not assess model probabilities.
- Verify the upstream pure foresight seed 1 separately. Check all
  covariate and exposure boundary conventions, synthetic histories
  and headcounts, event and risk membership, gradients, implied counts,
  objective and estimates against the upstream method on small cases.
  Keep failed and partial reproductions. No empirical rescoring.
