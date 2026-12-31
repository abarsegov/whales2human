# FL228 · Was 0.20 simply too large?

31 December 2026 UTC · @abarsegov with Codex. Exploratory after
FL226 and FL227 on [#5403](https://github.com/DenisSergeevitch/whales2human/pull/5403).
Restoring all courses cannot rescue the fixed recent-heading step
even when refitted. An overly large adjustment could still cost
more than a small correct directional signal is worth.

Keep the [initial plan](plan.md) and [refits](refit-plan.md). Grant
hindsight to choose one common real step from zero to 0.20 multiplying
the recent projection. Keep the [0.05,0.95] clip. Necessary criterion
only, gain >=0.01 vs own motion. Bound the best possible gain on the
original 54 measured tracks, the 93 issued with any ternary completion
and the 86 excluding speed failures. No new fit of the course direction.
The 54 use their original weights and held-block fits. For the 93 and
86 consider both the FL226 fixed probabilities and FL227 refits.

At fixed fit set each unknown target to agree with the recent direction,
optimal for all nonnegative steps. Maximize the exact piecewise quadratic
between clipping knots using endpoints and interior stationary points.
Report the right derivative at zero and the best available step, with
the smaller one winning ties. Check with direct forecast rescoring.

For refits use 201 steps from 0 to 0.20 inclusive by 0.001, exact FL227
integer upper and attainable bounds at each (at most 12 splits per
step). Add a continuous-step allowance of 0.00095 to the maximum upper
bound. At any completion a change in step of 0.0005 changes the clipped
probability by at most 0.0005. Squared loss differences on the clipped
range are at most 1.90 times the shift. All weights are nonnegative
and sum to one. Bound the entire family even if no single assignment
maximizes all steps. Validate at zero and 0.20, and compare with
independent direct held-block calculations at an attained solution.
Do not alter the grid, try another signal or infer a new positive
forecast from these hindsight bounds. A bound below 0.01 would rule
out a gain that large in this family on these records only.
