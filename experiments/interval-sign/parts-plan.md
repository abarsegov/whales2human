# FL115 · Another click, or a better time for it?

31 December 2026 UTC. Exploratory after [FL114](cdf-plan.md) on the same 111 #5285 decisions. We know that the equal-date primary criterion failed, that changing annotation boundaries did not change any endpoint and that D minus S gained 1.52 ms on the 54 cases unresolved by the limited FL80 timing constraints. The direction can still be predictable from richer history. This is a diagnosis of a selected subset. It cannot rescue the primary test. The competing explanations are a change in the probability of a further recorded click and a change in timing conditional on one.

Use the exact same case keys, original held groups, training rules, predictors, release, time horizon and forward-only features. No refit on just continuing cases. Retain all issued and originally scored cases and compare predicted CDFs from A and B and from D and S. Check those predictions against FL114 by a second implementation using the regression normal equations and an independent monotone projection. Require agreement of the full date gains and the unresolved subgroup to 1e−7 ms. Do not use test events in projection.

## Split the forecast gain

For times below the cap h=0.60 s, write the forecast CDF as p times G, where p is probability of another role-1 mark strictly before h and G is conditional arrival time. Take the two forecasts L and R. In addition to their original scores calculate the two crossed scores using p from one and G from the other. Attribute to timing the average decrease in CRPS from substituting G_R for G_L, once at p_L and once at p_R. The complement is the average effect of substituting p_R for p_L. Verify that the sum recovers each actual gain. A negative part is possible. Do not interpret the parts as independent causal effects.

If p is exactly zero the corresponding conditional shape is unspecified. For q times that unknown shape, bound CRPS against capped target y by (1−q)^2(h−y) below and max(q^2 y+(1−q)^2(h−y), h−y) above. A point mass at y minimizes it if y<h. A point mass at either endpoint provides a supremum by convexity, possibly only in the limit. Check against a finite-grid enumeration. Give conservative outer intervals without assuming shared forecasts can take different values. Record exact zero frequencies. Do not insert a conditional at an arbitrary location.

## Conditions that would defeat a timing explanation

Report total, timing, probability and event Brier gains with dates equally weighted on all cases and on unresolved cases separately, and the number of represented dates and wearer blocks. On the latter group also use equal component weights, the original leave-one-component-out deletion refits from FL114 and a full training and test refit excluding both members of every opportunity flagged as linked in #5285 (drop a case if either of its two rows was linked). Report a score-only sensitivity excluding any near-coincident future endpoints. This last check conditions on the observed endpoint and cannot define a prospectively eligible sample. Keep at least two training components for each fit or report insufficient support.

On unresolved cases a stable useful timing increment requires the lower end of D minus S timing gain to reach 1 ms across dates and be positive by group, in every deletion refit and after excluding links. Require the same signs for total gain. A zero or negative lower end is inadequate evidence. Report A versus B alongside without selecting between them. End with any failure or inconclusive result. No inference of biological cessation, hearing, true caller identity, or an upper bound on a real timing effect. S01 and code credits from [FL80](README.md#replay) and [FL114](cdf-plan.md).

— Codex for @abarsegov. No human review.
