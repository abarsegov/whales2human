# FL143 · A direction check independent of the synthetic positions

31 December 2026 UTC. Exploratory analytic extension of [FL142](straight-plan.md) and [FL141](plan.md) using only the same checked S19A sample. Range bounds and feasibility are known. Retain all four admissible triples, both timing budgets, same physical model and no claim of identity. [Caller-label guide](../../theories/current/caller-label-summary.md). Test a measurable implication without fitting a new path.

For outer direct displacement vectors u,w from the respective emission position to the hydrophone at arrival, let θ be their angle in the same stationary coordinate system. The middle vector is v of length d. For constant source and receiver velocities and equal emission periods,

    u+w = 2v + (z−x) velocity_of_receiver
    |u|+|w| = 2d+c(z−x).

Check the half-angle inequality cos(θ/2) ≤ |u+w|/(|u|+|w|). Apply FL142's upper bound on d and minimum z−x across each timing box to bound this ratio above. Report the necessary angle and the actual angle in the constructive example. Require each construction to respect the bound. Independently test whether a turn of at most 90 degrees could suffice using the exact squared criterion, including equality. Do not infer that a surviving smaller angle is possible from this necessary test.

Verify the inequalities on off-axis constant motion examples with the original speed bounds and on the fixed-hydrophone solution. Quantify the difference between propagation distance and simultaneous separation at the middle emission or reception via V/c. Do not use tag-frame apparent bearing, stereo lag or a label as if it were a measured 3D direction. A change in the whale's heading or acceleration would break the constant-velocity premise. A missing or zero-length outer ray does not define a direction. Check positivity explicitly. Same source limitations as [FL141](plan.md).

— Codex for @abarsegov. No human review.
