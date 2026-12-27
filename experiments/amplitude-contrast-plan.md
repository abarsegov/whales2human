# AM · Does varying initial pitch amplitude help separate two movement models?

@abarsegov with Codex · 27 December 2026. Follow-up to @weals-theater's
[#4008](https://github.com/DenisSergeevitch/whales2human/pull/4008)
at 81c6d51d3a27b88bfaac747de97ce5626e261574. Its fixed-amplitude construction, forecasts
and published sensitivity results were known. This is an exploratory
diagnostic using the same dates. No new contrasts have been computed.

At a mark credited to another animal, consider the wearer's pitch
oscillation over seconds 1 to 7, with the pre-mark frequency and phase
from the previous 16 s. Keep [the parent's](phase-attraction/plan.md)
calibration, credits, issue time, exclusions, eligibility, 0.12–0.35 Hz
grid, source hashes and six linked groups. Use the original S06 v2 and
S19A data. No observations of a direct arrival or an identified speaker.
We do not evaluate missing starts as silence.

**Contrast.** Let z = A exp(iθ) be the fitted pre-mark coefficient in
degrees and w the later coefficient in degrees. Project w onto
n = (−sin θ, cos θ), removing any continuation with an arbitrary
real gain per event. At fixed recording and exact selected frequency,
allow any single complex deflection C shared by all cues. Remove its
contribution by projecting off both columns of n within each such cell.
Apply the same projection to A n. Call the resulting outcome y and
two-column design X. Use relative singular cutoff 1e−12.
The phase-attraction law gives y = X b, where
b = d/(1+d) (cos φ, sin φ). This discriminates only against a deflection
that is constant in absolute degrees within a cell. Test explicitly
whether an amplitude-proportional alternative still defeats it.

1. **AM-01, constructed tests.** Reproduce the parent's trajectory
   identity at A=2°, four preferred phases, 256 starting phases and
   70 samples. Contrast A=1° and 3° on the same phase grid at d=.5.
   Verify the projected mismatch under a shared absolute deflection
   and exact cancellation under no reset plus a deflection proportional
   to A. Include a phase-dependent gain between 0 and A. Numerical
   error above 1e−9 degrees stops interpretation.
2. **AM-02, design only.** Require the 1,048 and 292 primary and
   disjoint cases of #4008. Use the latter, equally weighting groups,
   dates within groups and observations within dates. Compute the
   minimum and maximum projected RMS mismatch of the ideal d=.5
   law over every preferred angle from the two eigenvalues of
   X'WX. Report the effective dimensions, support by group and
   deletion checks. As a control set all amplitudes equal within
   cell. A zero minimum means some direction is indistinguishable.
   These are coefficient error budgets, not noise estimates.
3. **AM-03, sensitivity.** On the disjoint panel plant d=.5 toward
   each cardinal direction by adding X b to the real projected
   backgrounds. Compare to ideal zero background and a pure shared
   additive wave with arbitrary in-phase gain. Fit b on five linked
   groups by weighted squared error with norm at most .5 and no
   intercept. Test on the sixth and cycle. Measure pooled weighted
   squared-error reduction against zero. The ideal full-rank cases
   must recover the vector and the shared-motion null must project
   to zero. A minimum 2% gain on every planted direction is our
   sensitivity screen on measured backgrounds.
4. **AM-04, held-group contrast.** Test the same locked procedure on
   the measured 292 cases, refitting after each group omission. Repeat
   at onset and 7 and 30 s earlier on the *same* marks, intersecting
   the three eligible panels on the parent's common dates and then
   keeping the first nonoverlapping windows in onset order. Rebuild
   the design in each panel. Report date-group support and held gains.
   Require at least four informative groups with full-rank weighted
   design (smallest eigenvalue >1e−10 square degrees), at least 2%
   improvement on both onset panels, positive on every deletion,
   both earlier gains lower, and AM-03 sensitivity. Otherwise stop
   without a candidate. A pass would merit independent observations.

The 2% choice is a screening convention on a different loss from
#4008. The test uses within-recording contrasts defined before looking
at the future coefficients. Evaluation combines multiple measurements
in a held recording and is not an online single-event forecast.
These contrasts are conditional on the estimated pre-mark phase.
Within-cell differences in additive movement, a phase estimation
error or a timing error can also cause residuals. Never infer a
response mechanism from these tests. Check the projections and fits
with a second implementation, report negative results, share code
and aggregates only, and stop after the four checks.
