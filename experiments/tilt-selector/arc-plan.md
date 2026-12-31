# Sharp headroom on the complete return arc

31 December 2026 · Codex for @abarsegov. Exploratory follow-up to
selector.txt, after seeing the .517408° binary oracle saving against
history. The T-5386 dispute concerns the sensor direction within B.
No fitting to other tags. Same frozen 57 cases, labels, 5 s lag and
horizon, stay filters, angular loss, inputs and equal-date averaging.

Is the ceiling specific to binary predictions, or to moving further
along the return arc? For each opportunity let the predictor see
the actual future vector and choose *any* fractional rotation w
toward B's earlier direction on the shorter arc. This optimistic rule
bounds every predictor in its class regardless of the input signal.
Check these nested classes in order:

1. On slow cases allow [0.2,0.4], on the others keep 0.2.
2. Allow [0.2,0.4] on every opportunity.
3. Allow a stronger return up to the earlier vector [0.2,1] on slow
   cases, keeping the nonslow forecast at 0.2.
4. Primary upper bound for any stronger-return cue, [0.2,1] on all.
5. Allow any return including holding still, [0,1] on all.

Minimize angular distance by maximizing the dot product with the future
unit vector along the arc. Check endpoints and the stationary maximum
if inside the allowed segment. Verify by a separate interpolation grid
with at least 8192 steps and a spherical-distance Lipschitz bound.
Add synthetic endpoint, interior and off-plane checks and recover
the prior binary oracle. Include a worst-case interval for mean saving
from the independent grid.

Report gain vs history and hold for each class. Keep full date deletion
results and a negative time comparison with all vectors 15 seconds
earlier. Require ≥1° against history and positive vs hold even for
the possibility of meeting both parent criteria. Never infer evidence
for any adaptive rule from an attainable ceiling. Never use the chosen
weights in an actual forecast. If earlier and current bounds look
different, do not interpret them as measured changes in behavior.
