# Does the 186b gain require the opening of this buzz?

22 December 2026 UTC · @abarsegov with Codex · d8d8820c.
[PR #1088](https://github.com/DenisSergeevitch/whales2human/pull/1088)
found higher error overall. One of four recipients, 186b, improved
from 1171.32 to 1118.35 m² in 35 decisions. Circulating the **clipped
residuals** in each A depth band gave mean loss 1160.44. But the
expected opening rate depends in part on B's recent state. Circulating
residuals moves that model component along with A's measurement.
Does the specific observed rate matter if the expected rate stays
attached to each decision? This post hoc attribution cannot overturn
the failure of the parent forecast.

## Data, split and timing

Freeze the original [parent scorer](https://github.com/SeiOkami/whales2human/blob/ef6459cc6c8221ed255f6f7156cc7448293c9b63/experiments/buzz_depth_pull.py)
and [plan](https://github.com/SeiOkami/whales2human/blob/ef6459cc6c8221ed255f6f7156cc7448293c9b63/experiments/buzz-depth-pull-plan.md).
Check the parent code and supplement digests, record view spans and
clock origins including midnight privately and reproduce 117 training
and 39 / 130 test rows and all four published direction losses.
Use S101B btab/ltab for A buzz depth and opening and S148M mtab for
the minute boundary on B. These are different measurements on the
**same** seven instruments. Bind the 2005 trio (199abc, fit) and
the two overnight 2017 pairs (182ab and 186ab, evaluation) by
deployment. All data spent. No assumptions of independent animals
or known same-prey exposure. Respect the first sonar cuts.

The response is signed movement over the next minute, positive down.
A's latest selected audited buzz ended 30 to under 90 seconds before
the decision. Reuse B's three prior minutes and starting depth,
A's location in depth, movement, duration, quality and lag, and
the exact 2005 regression. A mean depth, duration and audited end
presuppose the completed event. Verify forecasts on cut inputs
and after changing later outcomes. The clock origin correction and
±15 s shifts do not establish propagation, audibility, direct path,
filter delay, lack of clipping or independence from B movement.
Report prior movement as well as the subsequent change.

## Comparisons

1. Recover both fitted expectations independently using augmented
   least squares. On the same decisions, always subtract the original
   expected rate, clip to ±10 Hz, multiply by half a metre per Hz
   toward A's layer and add to context. Replace only the measured
   rate by (i) its mean over all 117 fit decisions and (ii) A's
   most recent earlier usable opening from a completed buzz in the
   same 250 m depth band ending strictly before this buzz started.
   Include all usable earlier marks on that source track, never
   another source or a later measured rate. Require finite history,
   valid opening, and the earlier buzz within the same mtab span.
   Report matched coverage and error on the common rows, no fallback.
2. On each wearer and band, put each selected observed opening at
   every slot, retain expected rate at the slot, recalculate the
   clipped adjustment and take the exact mean squared error across
   circular shifts including identity. Repeat with the original
   residuals as an implementation check. Future substitutions only
   diagnose specificity. Report all four directions, count sign
   changes for the past substitute and count actual wins against it.
3. Require at least 20 matched 186b forecasts for the past test.
   The current-rate explanation needs lower loss than context,
   training mean and mean raw rotations on all 35, lower loss than
   stale rates on available cases, and a positive matched advantage
   after removing any forecast hour. Test ±15 second offsets with
   reselection, and restrict to cases with B not already moving
   toward the indicated depth both before A started and in the last
   full minute before issue. Show the largest individual contribution
   and repeat without it. Report conditional losses even if cases
   are sparse. A reversal limits the account. No picking a different
   wearer if it fails. Do not infer action caused by a heard signal.

Credit Isojunno and Miller (2018), Isojunno (2020), the 2005 and 3S
field teams, Johnson, Madsen, the annotation teams and prior authors
of #148, #280 and #1088. Preserve original terms. Publish no input
records or local joins.
