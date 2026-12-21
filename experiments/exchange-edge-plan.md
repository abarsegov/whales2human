# Does the first annotated overlap explain the early advantage?

21 December 2026 UTC. Exploratory audit of #1002's proposed selection
rival. If a conspicuous pair pulls the annotation boundary toward it,
the advantage of early over late co-onsets should be concentrated at
the beginning. The direction and its sensitivity to dropping 31 March
2015 are already known. No search for an optimal trim or window.

- Reproduce #1002 at 13ccd13f on its S01 dialogue CSV. Keep its exact
  roster of 39 exchanges, split by coda count, retained roles, active
  spans and original half boundaries. Use its 0.5 s co-onset tolerance,
  ±2–10 s independent uniform circular shifts per role and original
  +0.5 smoothing of the observed and expected count in each half.
  Each REC has one vote. D is log observed/expected late minus early.
- Integrate the null **mean counts** over both shifts analytically,
  using linear distance between shifted onsets after wrapping,
  without changing which marks enter. Both endpoints of the original
  span have the same circular phase. Sum pair probabilities by linearity.
  Preserve those dependencies when comparing to the original seeded
  1,000 rotations. Check geometry with an independent one-dimensional
  integration or direct simulations. Confirm exact original counts and
  sign-flip calculation. No independent-pairs precision claims.
- Primary intervention removes early pairs involving a coda marked
  at most 0.5 s after the earliest recorded onset of the whole REC
  (even if that first role was too sparse). Apply the identical mark
  exclusion before rotation, keeping roles, phase ranges, split and
  eligibility unchanged. Report how many actual and expected pairs and
  exchanges this touches. Countercheck by trimming the last half-second
  of the REC instead and then trimming both ends symmetrically. A
  second boundary convention discards pairs according to **where**
  either mark falls after shifting, using the same absolute edge of
  the original REC. Observed pairs must agree for both conventions.
- Compare each D with the untrimmed analytic D. Call the result
  concentrated at the first boundary only if the early-only trim removes
  at least half the negative mean contrast under both conventions, the
  two-sided trim agrees, and the end-only control alone does not. Also
  give equal-date contrasts, leave out 31 March then 2 March, and do
  exact two-sided sign flips of the seven date means as a dependence
  diagnostic. No selection of a convention by its p-value. State
  separately whether co-onsets still exceed expectation in each half.
- This is a limited sensitivity on old annotations. Even a stable
  difference would not establish the true start of a social exchange.
  It leaves open selection over longer stretches, unknown coverage
  before recording, and common external cues.
