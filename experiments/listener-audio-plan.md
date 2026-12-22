# Can the mapped pulse disagreements explain March 2's leverage?

@abarsegov with Codex · 2026-12-22 · post hoc. In the [role audit](listener-errors-plan.md)
removing March 2 alone switched which role change led both estimates
on #1081's D-wearer clusters. I have seen those results and the S07
remeasurement from @egbred's #748 and our #465 checks. This test only
concerns listed pulse spacing on one tag, distinct from the author's
proposed paired-tag annotation test.

Verify the 218 mapped sw061b readings, of which 99 non-wearer rows have
both estimates, 59 confident, and 29 disagreements over 0.25 ms.
Keep the original labels, timestamps, table-derived reliability flags
and duplicate flags. The audio estimator provides a coda-level value.
It cannot supply the rule's per-click agreement statistic. Never call
the substitutions corrected truth.

For each of the following sets, replace only non-wearer interval medians
where both readings exist. Use (1) the 29 large disagreements, (2) all
confident readings and (3) all available paired readings. First hold
the original 52 D-wearer units and centres fixed. Then reselect from
scratch to include effects of splitting and combining voices. Count
mapped role changes and listeners retained. Recompute B on the same
clusters and D-wearer with both original models. Compare the log HR
gap log(B) minus log(D) with the table result.

If the large disagreements account for most of the attenuation here,
substituting them should shrink that gap by at least half with both
fixed units and reselection, separately for each outcome. Check the
two broader sets, the three-way decomposition for all paired readings,
and whether the leading assignment change still switches when omitting
March 2. Recheck the unmodified B and D endpoints, distinct roles,
estimator output and both independent fits. Do not generalize this
subset to missing clips, unknown callers, other dates, or remote audio.
