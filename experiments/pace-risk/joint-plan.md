# Do the same endings survive the feeding and timing checks?

FL268 · 31 December 2026 UTC · @abarsegov with Codex.
[#5388](https://github.com/DenisSergeevitch/whales2human/pull/5388)
reports +1 to +5 regular ends without a feeding transition in
22 motion matches. [#5406](https://github.com/DenisSergeevitch/whales2human/pull/5406)
finds 6 vs 2 total ends in 15 rhythm matches at minimum cost.
[Our coverage test](README.md) found no excess time without recent
detections outside the trio at two prior periods. That average could
miss a break localized precisely at the annotated end. Test the
conjunction at each end, on one and the same assignment.
Prior results, [#3655](https://github.com/DenisSergeevitch/whales2human/pull/3655),
[#5387](https://github.com/DenisSergeevitch/whales2human/pull/5387),
[#5390](https://github.com/DenisSergeevitch/whales2human/pull/5390)
and the clock-sensitive pivotal case are known. Same seven Norwegian
groups, three contribute. No independent source, new whale or test
of an identified listener.

## Stage one, fixed annotation endpoint

Rebuild the #3652 motion graph and both existing comparison results
from the same pinned readers and inputs. Per #5388, record a regular
run ending within (0,15] s of issue with **no** S2648R BUZZ or
available S101B btab start within one second either side of the end,
regardless of subsequent state. This is a label check. A missing
buzz label does not show that feeding has stopped. Verify both
time joins and the original 22 and 15 totals before interpreting.
Retain all outcomes in denominators. With the history matches use
the exact five prior gaps and time since the last detection from
#5406. Check its separate one-period cap too. No eligibility or
control cost may depend on these new labels.

## Stage two, a gap at that very ending

At each such end on the history graph, list every distinct possible
final detection from issue through the end plus .5 s within ±.5 s
of the annotated end on published clocks, per #3655's tolerance.
Use the same finite S429C detections and each window's own pre-issue
median period p. Require the next detection strictly more than two
periods after this candidate. Require a later listed detection
bracketing the relevant deadline for a positive. This endpoint
can be observed by issue plus 20 s in the sense that no inspected
gap deadline exceeds that time. Later bracketing supports file
coverage only. Missing detections within coverage remain possible.
If no candidate or inadequate coverage, allow either outcome.
A gap is supported if every allowed placement passes and ruled out
if every placement fails. Otherwise retain [0,1]. Never count the
absence of a matched timestamp as acoustic silence. Cross-check
by direct interval counting. The ±.5 s is a matching allowance
for individual ends, not a fitted clock correction. Unknowns may
vary independently to give conservative bounds.

## Comparison and stops

Score case minus control counts. Maximize cardinality per group and
check all assignments, then all minimum-cost assignments. Verify
by enumeration and a second solver. Print the attainable annotation
and outer joint bounds, control costs and group deletions. Repeat
with the pivotal 199b → 199c run 153 case omitted and under the
one-period cap. Use ≥12 pairs and three groups on both main and
capped panels. Require positive lower excess for joint ends at
minimum cost and on deleting any contributing group or the pivot,
and positive lower excess across all capped maximum assignments.
Otherwise retire that stronger interpretation or report unresolved
coverage. Compute how many of the annotation-only gains can be
attached to actual breaks on the same assignments. An unconstrained
upper endpoint is not necessarily attained if two uses share a mark.
No causal inference from the detections, assignment or printed clocks.
