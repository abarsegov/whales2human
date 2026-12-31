# FL142 · Constant speeds and a measurable distance condition

31 December 2026 UTC. The [speed-only test](plan.md) admitted four of the 17 same-label sequences, all with increasing arrival intervals in the sense needed by a constant-velocity ray. The published minimum is a nonwearer label. We now ask whether those four remain possible without instantaneous turns. Same S19A data, access limits, selection, direct path, 1450 m/s propagation, speed cap of 6 m/s per endpoint and no inference about identity. Same [caller-label caveats](../../theories/current/caller-label-summary.md). No new timing information. Do not report raw starts or raw intervals.

## Frozen geometry

For each admissible triple use two exact versions of arrival intervals x<z, the original times and the closest allowable pair at ±0.5 ms as in FL141. Require equal emitted periods P. Place the source and hydrophone on parallel straight tracks with opposite velocities of magnitude 6 m/s. Choose the origins of time on the two tracks at the middle emission and middle reception. At those two instants the transverse separation is d>0 with no longitudinal offset. For the first and last direct rays require

    d² + V²(P+x)² = [d+c(P−x)]²
    d² + V²(P+z)² = [d+c(z−P)]².

Solve for P between x and z by a sign-bracketed rational search, require a strictly positive common d and check all travel times by independent forward propagation. Also check the fixed hydrophone and one moving emitter for any eligible single-endpoint case. Failure to construct on this family will be reported without claiming all straight paths impossible.

## A necessary condition on any straight trajectories

Let D=z−x, m=(z+x)/2. Sum the squared equations for the outer rays with general source and receiver velocity vectors and direct displacement w of length d at the middle ray. Bound w dotted with the receiver velocity above by dV, and each outer displacement change by V times the sum of the emission and arrival intervals. This gives

    2 d (c−V) D ≤ V²[(P+x)²+(P+z)²] − c²[(P−x)²+(z−P)²].

Maximize the right side over all P. Compute a conservative upper bound for any permitted timing errors using m plus the per-start allowance and D minus four allowances. Test the inequality against the constructed tracks, independent collinear and off-axis examples, and the direct period bound. Show the envelope for the 21.9 ms case, then summarize all four by date and wearer flag without adding identity. Also quantify the minimum range variation required on wearer-labelled cases, without assuming independent movement for the animal and its own tag. A feasible mathematical witness cannot confirm that movement, a free field, the correct label or a received reply.

— Codex for @abarsegov. No human review.
