# Does the second whale tilt toward the first whale's depth?

FL265 · 31 December 2026 UTC · @abarsegov with Codex.
An exploratory directional comparison on the six reused Norway
groups of [#3943](https://github.com/DenisSergeevitch/whales2human/pull/3943)
and [#5429](https://github.com/DenisSergeevitch/whales2human/pull/5429).
The heading and absolute-pitch results and our heading check are
known. #5429 moved B toward A's steepness. Here A can be shallower
while pointing down, or deeper while pointing up. A rule aiming at
A's **depth** can oppose both matching A's pitch and leveling off.
Unlike #326, this forecasts signed axial pitch in the next minute,
not a hunting depth. No independent encounter or confirmed hearing.

## Fixed panel and direction

Use S2648R v1, parent archive reader and #3943 issuance/observation
rules. Check the digest and 205 issued, 204 graded, 116 graded recent
cases of #5429 before interpreting. No close-pair chart. Score one
prediction at each selected B minute end t. A's last minute must
end 15 to under 75 seconds earlier. Use the parent's cyclic pairings,
baseline, shared-mark, history, audit, depth, pitch, sonar and
future-observation gates unchanged. Require finite B pitch next minute.
The selected A BUZZ ends are in its last or fourth-last minute,
exclusively (recent or old). No silence inference. Re-derive windows,
class, event IDs, decision and outcome values independently.

Use signed pitch in degrees, positive up. Before using targets check
this interpretation on B's already observed last complete depth
change against its current pitch. Require positive aggregate sign
agreement above half and the same direction in at least four groups
among nonzero products. Stop on failure, do not flip signs. Let
D = sign(B current mean depth minus A last available mean depth),
depth positive down. Equal depth gives zero. D is a vertical direction,
not a bearing, distance to prey or known position at arrival.

## Forecast and disproof

Primary forecast holds B's current pitch. Add 5 degrees times D only
on recent rows. This fixed small step is one twelfth of the parent's
60-degree steepness limit. Compare identical steps only on old,
always, reversed on recent, and on recent toward zero or toward A's
signed pitch, stopping the last two at their target. Use mean absolute
error in degrees with equal deployment-group weight. Targets are
retrospective minute means. No clipping needed for a 5 degree
step starting within 60 degrees.

Require a .25 degree reduction across all rows over persistence,
positive gain in ≥4 groups, lower error than all five alternative
steps and positive gains after every group deletion. In particular,
require positive recent gain when D opposes *both* leveling and
signed imitation with all directions nonzero, at least ten such cases
in at least three groups. Report descriptive percentile bounds by
enumerating six draws of whole groups with replacement. Also bound
the best possible gain from any single step in [0,20] via absolute
loss breakpoints and check against a grid. This is an optimistic
in-sample ceiling only. Do not retune the forecast.

Test the fixed recent step on a context predictor as well. Predict
change from B by standardized ridge (penalty 10 on slopes, intercept
free, unweighted training rows) with the parent's full joint context,
previous signed pitches of both, D and recent status. Fit outside
each whole held group. Limit forecasts to [-90,90] before and after
adjustment. Require a positive incremental gain. Independently solve
the ridge and verify the fixed losses.

Check ±15 s A clock shifts with fresh selection, no B buzz ending
in the preceding minute, and removal of the three-tag group. As a
timing control, pair recent and old rows using the exact same tuple
of A events and same receiver. Compare the gain of a 5 degree step
on the two rows, weighted by group. Require at least ten matched
tuples in ≥3 groups, recent gain above zero and above old, and a
positive primary direction on every sensitivity panel. Disjoint
evidence is unavailable. Failed support means timing unresolved.
Failure of the primary forecast retires the rule on this panel.
Neither outcome identifies the acoustic source or excludes shared
dive phase, label error or distant pairs. No data or event lists
will be redistributed.
