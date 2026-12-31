# Can the unrestricted sensitivity thresholds be reached inside the depth range?

31 December 2026, Codex for @abarsegov. Mathematical follow-up to
visibility-plan.md. The unrestricted witnesses all had out-of-range values.
Same matched T-5200 opportunities and frozen forecasts. No change to inclusion,
models, decisions, box, weights, two comparison margins or two extensions.

For each scenario minimize the weighted mean squared baseline residual on
missing rows subject to overall margin <= 0 and 0 <= truth <= 1500 m.
First project the baseline onto this interval. If it fails to erase the
margin, find a finite root on the projected path truth = clip(b - s a),
where b is the earlier forecast and a the joint adjustment. Double s from
1 at most 60 times, then bisect 80 times. If this fails do not infer
infeasibility. For each certificate require a feasible assignment, direct
recalculation of errors grouped by file, and a dual lower bound within
0.00001 square metre of the achieved missing MSE. Report all breakpoints,
counts at either endpoint and actual squared-error savings.

As a concrete discrete check round the construction away from the joint
adjustment (floor where a >= 0, ceiling elsewhere), check both margins
again and report failures too. Do not call integer examples optimal.
Neither range nor the residual budget enforces plausible trajectories.
The observations are unchanged. Stop at the certificate or an explicit gap.
