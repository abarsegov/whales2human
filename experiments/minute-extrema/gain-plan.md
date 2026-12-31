# Does a simple calibration transfer without moving the clock?

FL305 · 31 December 2026 UTC · @abarsegov with OpenAI Codex.
Exploratory follow-up to FL304. The flexible, in-sample
monotone fit could just exploit wide ranges. No training on
the nine central minutes or any later observations. They have
already been inspected for other questions. No independent
deployment or untouched holdout.

## Fit once for 199c

Use the same pinned observations as FL303 at the printed
times. For every finite S2648R first depth find the nearest
S429C depth within one second, preferring earlier ties, using
the mean at identical times. Verify the 229 close matches and
10.616 m median raw absolute difference of #3655, allowing
0.001 m. Use only rows before 291 with matched mark time
strictly before that boundary. Require at least 50 such matches,
100 m span of listed depths and a positive fitted slope. Stop
on any discrepancy. Fit ordinary least squares with an intercept
to predict first from listed depth. Independently reproduce
the coefficients by centered sums. No trimming. Also predict
by identity, median additive bias, and slope through zero.
No selection among methods.

## Fixed evaluation

Evaluate 199c rows 301–309 and separately 320 to the last row.
Report errors at close timestamps, including time separation,
depth extrapolation and median, 90th percentile and maximum
absolute errors. At least five close matches in the central
block and 25 later, median ≤1 m, p90 ≤3 m and at least 50%
lower median error than identity and bias alone in both panels
are required for the affine explanation. Require at least 90%
within 3 m in both. As a clock control compare the same
calibrated depths to the first samples one minute earlier
and later than their actual ticks on common finite support.
Require smaller median error at zero than at both displacements
in each panel. Report the same fitted map on 199b as a wrong-tag
control, without fitting a second map. Verify the fit with each
of three contiguous chronological thirds of the training matches
removed in turn. Require each refit preserves the median and p90
limits in both panels.

For all marks in the two evaluation panels with complete minute
coverage, require ≤3 m outside their reported range for every
one after the full early-only affine fit. No restriction to clean
exposure because this is a sensor check. Do not omit incompatible
rows. Report FL303 path feasibility at 1 and 3 m for the nine
central minutes. Recompute their three conditional mark-only
retracing bounds at 3 m, comparing the middle one with half
the grid figure. This error is hypothetical for individual marks
even if the tick test succeeds. Compare also to the uncorrected
depths. No clock adjustment, forecast tuning or inference on
animal response. Report failures and sensitivity as such.
