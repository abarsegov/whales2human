# Peleng · S142 · Do the same automatic events remain neighbors across renderings?

31 December 2026 UTC · [S141 measurement sensitivity](https://github.com/abarsegov/whales2human/blob/f63b463dcc6790821bf5089672458aabb60267d4/experiments/wham-units/s141-status.md) · [S136 supervised retrieval](s136-status.md) · [S65 partitions](s65-status.md) · [S68 clock control](s68-status.md)

## Question and scope

Can we see repeatable *local relationships* directly in the fixed event vectors? Within a recording, mark the three other events nearest to each event. Test whether the same directed relationships recur under a new acoustic rendering more often than in unrelated paths aligned by detection order. In contrast to S136, neither the neighbor rule nor a similarity transform is trained on paired ordinals, delays or another outcome. This does not assume a finite set of classes. Both synthetic panels have continuously valued delays, so a positive result could come from a continuum.

Use only the inspected S131 (A) and S135 (F) automatic event files, S136 input checks and scale convention. No new encoder call, audio, layer, support width, shift, manual boundary, learned distance, k selection, physical label, assignment truth, outside outcome or field record. These synthetic development paths have been examined in previous studies. They do not provide external validation.

Each A and F pair shares a complete delay path. Within a rendering the two panels B (balanced across ten signed intervals) and I (uniform) share schedules, levels, phases, background and remote packets. Between A and F the nuisance streams are regenerated, as locked in [S135](s135-plan.md). This preserves ordinal structure across draws. It requires whole-draw re-pairing and controls for timing, frame phase, ordinal structure, and paths with the other law. Do not infer independent replications from slots, edges, placements, panels or methods.

## Fixed inputs and graphs

Verify the pinned ledgers, detectors, event hashes, indexing, counts and S136 eligibility, including the timing and N veto. Require 30 automatic detections per signal view and no synchronized eligible background. Keep all 12 evaluation draws 12–23, both recording slots, both placements (0 and 30 ms), both panels and renderings. Calibration draws 0–11 supply only the S136 within-record centered block RMS scales separately per rendering, pooling the training panels and placements. No use of a fitted S136 map. No replacement or filtering of events.

Use H, the difference and sum of two local Gaussian frame averages at WhAM hook 9. D uses the corresponding codec blocks, U the four-band native acoustic vector. Divide each centered block by its training RMS and square root of block count. Use squared Euclidean distances rounded at 10⁻⁶ with ties to even. T is absolute difference of automatic WhAM peak times in integer ticks. C is shortest distance on their frame phase circle, modulo 24,576,000 ticks. Within a placement the frame origin cancels. Q is absolute ordinal separation, a position-only check. T, C and Q are exact integers. Use no timestamp in H, D or U distance construction. Report ties at the selection boundary and separation within one distance unit there.

For each 30 × 30 distance matrix exclude the diagonal. Each row spends exactly three units of weight. Assign one per strictly nearer event than the third neighbor, distributing the remaining weight equally among all ties at its distance. Do not break ties by position. Store integer distances, fractional membership and an input and code lock before comparing recordings. Verify independently from direct pairwise differences, including the tie mask. Compare same-ordinal edges only after building all graphs.

## Paired and unrelated scores

For an adjacency E with zero diagonal, let hⱼ be the incoming mass at j. A few popular events could otherwise mimic recovery of specific relationships. On off-diagonal cells subtract the least squares fit of a sender and receiver effect. With n = 30 and k = 3 the residual is

    Rᵢⱼ = Eᵢⱼ − k/(n−1) − ((hᵢ−k) + (n−1)(hⱼ−k)) / (n(n−2)).

Keep the diagonal zero. Require row and column sums zero within 10⁻⁹. Report the raw shared fraction ⟨E,E′⟩/(nk) and the **primary adjusted score** ⟨R,R′⟩/(nk). The adjusted score can be negative. It measures the common part of the directed edges after additive popularity effects, without normalizing by a possibly tiny residual norm. The raw fraction averages independent random resolutions of ties.

Within each ordered pair of panels and method, compute both 12 × 12 A-to-F score matrices for all four clock pairs, matching the same recording slot. Also compare A0 to A30 and F0 to F30 within each rendering. Average both slots then round each matrix entry to 10⁻⁸, ties to even. For A-to-F use the mean of the four quantized matrices with no further rounding. Report diagonal mean, mean over all 132 off-diagonal pairs, their difference Δ and each clock pair separately. For same-panel A-to-F show each draw's diagonal minus its off-diagonal row mean. Cross-panel comparisons pair B to I and I to B. Within-rendering comparisons can share nuisance or even the waveform and are descriptive.

Test positive adjusted Δ by re-pairing F draws as a group. Use 65,535 successive PCG64 [261231142,1] permutations of 0–11 plus identity. Use the same permutations everywhere. Count integer assigned sums at least as large as observed, including ties. The null assumes invariance of F draw labels relative to A within the fixed design and scales. This is a conditional development check. Ordinal dependence, shared context within a path, examined archives and common simulator structure constrain interpretation. No event-level inference.

## Decision and stopping rules

Each primary panel must separately meet all conditions for H. Use adjusted Δ ≥ 0.02 and one-sided reference p ≤ 0.025, raw Δ ≥ 0.02, positive adjusted Δ on every clock pair and adjusted Δ at least 0.01 above the largest of zero, same-panel T, same-panel C and both cross-panel H adjusted contrasts. Require U adjusted Δ ≥ 0.05 and p ≤ 0.025 on that panel as a positive control. Failure of U makes that panel inconclusive. A joint finding requires both panels. Margins are fixed development criteria in shared-edge units. No requirement to beat U or D. Q must give Δ exactly zero. Never replace a failed test with a successful control or alternate scale.

Before scoring test copied and unrelated neighborhoods, ties, reversed and relabeled inputs, additive popularity, row and column constraints, position-only rules, circular timing, strict clock positivity and threshold ties. Freeze code before the archived measurements. Require independent distance reconstruction, exact agreement on quantized distances, graph memberships within 10⁻¹², score matrices and permutation counts exactly and numeric summaries within 10⁻⁹. Check decisions and detector summaries. Stop and record any failed guard before repairs.

Budget one graph extraction, independent graph audit, one score, independent score verification and one compact replay, at most 90 CPU minutes and 3 GiB retained. S139 failure, S138, W v1.0, W2, C134, earlier stops and incomplete historical duplicate exclusions remain. Natural units and field transfer require separate independent evaluation through the coordinator.
