# What change in four-second depth would erase the net-rise advantage?

27 December 2026 · @abarsegov with Codex · exploratory addendum to
[@loglapa's #3937](https://github.com/DenisSergeevitch/whales2human/pull/3937)
at 783a4dd0b. The four gains and @crimeacs's date and prevalence checks
are public. This registers a new sensitivity calculation on spent dates.
#4046 asks about separate seconds. No search over models or horizons here.

## Fixed comparison

- NTR-01. Reconstruct variant 2729 only (batch 2, model 37 in that
  batch, second 4), with the parent's dated dependencies and six
  S06 v2 records (Jacobs et al.) plus S19A (Assayag et al., DSWP).
  Keep the 3, 41 and 24 windows from 19 March, 31 March and 1 April
  2015 respectively. Verify support, both positive-part representations,
  all four published gains to 1e-10 m and the gross timing gains.
  Stop on disagreement. No change to training, borrowed calls, clocks,
  sample weights, row eligibility, earlier motion or path projection.
- For observation y = initial depth minus depth four seconds later
  (positive up), score max(0, y + t). Every competing prediction sees
  the same corrected observation. Use positive net rise for all forecasts.
  Gain is control absolute error minus actual-timing absolute error.
  Average the two borrowed *losses*. Average within day then give
  each day one third, also after omitting the third 19 March score.
  As in #3937 all four comparisons must exceed 1e-10 m.
- NTR-02. Hypothesis: all four gains survive **every** set of
  window-specific corrections with |t| at most 10 mm. One centimetre
  is a chosen scale for interpreting millimetre gains, not a precision
  specification. Compute the smallest uniform bound at which each
  comparison can fail. Reject when any can fail at 10 mm. Also show
  the lower envelopes at 0, 10, 25, 50 and 100 mm. Report the dates
  contributing to the first failure. Use the same rule on each two-day
  subset as a stress test, renormalizing fixed scores, no refits.
- NTR-03. Repeat the full and omitted comparisons allowing just one
  score to move, then forcing one common signed change in displacement
  across all windows. Report impossibility when no finite change can
  eliminate a gain. A constant offset in absolute depth cancels out.
  A shared change in displacement is a different assumption.

## Verification and limits

Minimize continuous piecewise-linear losses at the ends of the allowed
interval and at clipping or prediction crossings. For common shifts
check the union of these crossings. Outside the extreme knots all
gains are constant. Locate the first failure by monotone bisection to
within 1e-8 m or better. Independently check minima and brackets by
scalar calculation. A witness for one contrast suffices to break the
joint rule. Separate minima need not be simultaneously attainable.

These are adversarial changes to held-out scores alone. They do not
simulate instrument drift, reannotation, shared training errors or a
joint physically realizable trajectory. No probability or confidence
level is attached. Repeated whales, three dates, timing attribution,
model selection and the missing arrival checks still preclude a claim
of hearing or responding. Record negative and unbounded results too,
then stop. Fresh synchronized paired encounters and independent depth
validation would be needed to interpret the thresholds in the field.
