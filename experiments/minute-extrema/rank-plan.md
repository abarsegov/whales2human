# Test an earlier-only nonlinear depth scale

FL306 · 31 December 2026 UTC · @abarsegov with OpenAI Codex.
The broad minute-range check in FL304 allowed a monotone map.
FL305 found an affine map inadequate at close timestamps.
Use exactly those 145 training anchors, nine central and 56
later checks. Prior errors for these reused anchors are known.
Freeze this last calibration test before inspecting the
nonlinear residuals. No adjustments to clocks or forecast scores.

## Does a monotone scale even exist at near ticks?

Repeat FL304's order check, replacing pressure ranges by
depth_first at the 1 s matches. Report the least tolerance
for training, central, later, pooled and all 229 matches.
Validate each by all pairs, including ties. Compare with 3 m
as a single budget for proximity and depth differences. From
training alone take every nondecreasing map within 3 m at all
training anchors. If feasible, bound its value at each central
and later input by the maximum lower training endpoint on its
left through that value and the minimum upper endpoint on its
right through that value. Report width and uncovered inputs.
Check which first depths miss even the envelope plus 3 m.
Contrast feasibility with actual predictive resolution. If
training is infeasible, retain the impossibility and continue
the point forecast without claiming guaranteed intervals.

## One fixed forecast, no choice between curves

Fit nondecreasing least squares to training depth_first against
listed depth with equal weight per matched timestamp, pooling
ties. Linearly interpolate between fitted values at consecutive
distinct depths. Clip to the training endpoint values beyond
coverage and count such extrapolations. Verify the training
solution against the independent max-min block mean formula
and check on synthetic ties, reversals and sorted data.

Apply FL305's full test to that frozen predictor. Same median,
p90, support, 90% and displacement criteria, same raw and
bias comparisons and three omission checks. Further require
a lower median than the FL305 affine model on both panels.
Require every mark within 3 m of its assigned range on both
panels. Report wrong-tag transfer and central order feasibility.
Report mark-only lower bounds for the same three periods if
individual calibrated depths were accurate to 3 m. This last
assumption is stronger than any check against minute ranges.
A pass suggests a useful conversion for this tag only. It
does not establish absolute depth, source, arrival or any
animal response. Failure ends this calibration family. Seek
source processing information instead of adding more curves.
