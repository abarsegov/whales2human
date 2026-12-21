# Can the forecast gain survive deleting every interior click?

21 December 2026 UTC. Post hoc after 2d99a4d1. The measured clock failed
against the projected one, yet the model combining the two improved the
pooled score. Does even that secondary contrast require knowing the interior
pulses in the test call? No new forecasts or tuning. The transformations
use future information and are only sensitivity analyses of fitted predictions.

1. Freeze every fit and decision in the half-second guard of 2d99a4d1.
   Reproduce the improvement of PC (projected plus actual clock) over P
   (projected) to 1e−7 pooled and in transfer. Do not change case selection,
   the training calls, onset features, projected probabilities or labels.
2. On each held date, transform only the input supplying actual click age.
   Keep the first and last *listed* click in each nonwearer row. Compare
   deleting all interiors and reversing all internal gap orders while
   preserving each row's endpoints and total duration. Apply each edit
   consistently across all decisions sharing a row. Report changed codes
   and gain over P in each case. Nonpositive gains on deletion support
   dependence on interiors only weakly because the edit can break coverage.
3. Give an outer bound for arbitrary edits. For each decision independently
   allow any subset of interior times, including none, within the original
   first and last ticks of each row with ≥3 clicks. The endpoints and rows
   with fewer clicks cannot change. Enumerate the latest age codes possible
   strictly before cutoff and strictly after E. Take extreme losses across
   those codes and both possible labels of each uncertain case. This is a
   superset of coherent edits. The bound need not be attained. Validate
   against exhaustive small integer cases and both coherent transforms.
4. Report pooled, equal-date, S19A, S04 and S19A→S04 scores. Reject
   necessity for *positive pooled and transfer gain with these fits* if
   both minimum gains on deletion stay above zero over unknown follow-up.
   State separately if both stay positive allowing even the outer edits.
   Count dates with positive observed gains after deletion. No claim of
   reliable cross-date improvement or equality. A positive residual could
   be due to call duration, the presence of other-voice activity, annotation
   choices, or the frozen weights, including training-time information.
