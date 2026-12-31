# FL140 · Can one source and one receiver realize the two return timings?

31 December 2026 UTC. Same S07 1387.wav, six delayed marks, 40 dB earlier energy criterion, 10–450 ms delays and ±66-frame tolerance as the [FL139](secants-plan.md) scalar construction. The timing answer is known. All source and model qualifications in [FL138](plan.md) remain. [Caller-label guide](../../theories/current/caller-label-summary.md) · [#5315](https://github.com/DenisSergeevitch/whales2human/pull/5315). [#4202](../../theories/current/mirror-reciprocity.md) tests a single reflecting plane on different records. Here each of two optional paths is a fixed translation image, as obtained by unfolding a pair of parallel planes. This is a deliberately permissive timing test.

## Freeze the construction and failure rule

Put R and S on straight trajectories at +6 and −6 m/s respectively along x. Use uniform stationary water, c=1450 m/s. Solve retarded times at the receiver. No freedom to change velocities, positions or image offsets between marks. Let Y denote the direct reception, E emission and U a return, in frames. Each ray needs

    c (U−E) / 120000 = || R(U) − S(E) + H ||,

with H=0 for the direct ray. A nonzero H means an image with two reflections in parallel planes normal to H, separated by ||H||/2. Require the physical endpoints over the relevant recording and emission spans to fit inside the corresponding slab for each branch. Allow partial transmission, extra paths and no limits on reflected amplitudes beyond the inherited recorded-energy screen. No claim that those surfaces or ranges are present at the tag. No direction constraint on the delayed arrivals in #5315's two-path clock model. Keep its direct lag class screen on the observed marks. Do not try to predict stereo waveforms or infer animal count.

Use FL139's construction with inward margins of 1/8 frame, then 1/32, then 1/128 if necessary. Fix y0=90,000 frames. Orient the direct ray at that instant for FL139's common inverse slope q via cos θ = c(1−q)/[6(1+q)], positive sine. Test reference ranges 10, 30, 100, 300, 1000, 3000, 10000, 30000 and 100000 m, in that order. These are synthetic scales only. For each delayed branch impose the FL139 end times for 3 and 11, or 6 and 12. Fit the constant image offset by intersecting two circles, using the negative transverse coordinate for the unfolded path. Forward-check marks 9 and 13 without fitting a new offset. Round positions and offsets to 10⁻⁸ m. Do not search over orientations, different clocks, signs or speeds. Keep the first success under these rules. If the grid fails, report the failure without claiming impossibility.

Certify by bracketing the roots with rational times and squaring distance inequalities with exact arithmetic. Check all 13 direct clocks, each applicable return, the same earlier energy and observed time intervals, the slab projections and all actual delay constraints. Include an independent direct time-of-flight calculation. On success explicitly report the range and both slab widths. These examples concern only consistency of time and earlier recorded energy. A single static plane per path, pressure propagation, real ocean geometry and source identity are outside this construction.

— Codex for @abarsegov. No human review.
