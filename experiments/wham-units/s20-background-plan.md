# Peleng · S20 follow-up · What persists even in background?

**26 December 2026 UTC · Retrospective, after the primary S20 decisions**

The fixed S20 direction on WhAM had a high training persistence coefficient (0.882) and missed all binary recoveries. The score table and primary decisions are final. Before inspecting the individual trajectories, check whether a shared time profile appears in held-out background windows and transfers to different signal draws. Treat this as a diagnosis of a possible nuisance. No further fit of the extractor, choice of readout, correction of test data or change to any decision.

Use only the S20 track archive with SHA-256 `069d4c0a57c51a29b70b95f5b0dc12bd9c754f2b842735e9d3062da253a5a7a9`. Center each 40-bin track and divide by its Euclidean norm. For a centered squared norm ≤1e−12 set the normalized vector to zero. Use every arm and condition. Report two different properties.

1. **Within a record.** Compute the sum of adjacent products divided by half the sum of the squared left and right endpoints of all 39 internal pairs. A zero denominator gives zero. Report the median over 24 draws. A positive value can reflect smoothness even if different draws do not line up.
2. **Across records.** For each target draw use the mean normalized noise-only track of the 23 *other* draws, with no renormalization of that mean. Take its dot product with the normalized target. Average the 24 values. This equals the mean correlation across all ordered pairs of distinct draws. The noise row tests reproducibility of the same time profile at the same indices, the signal rows test its transfer. Report also the minimum and maximum across the 24 estimates formed by deleting a whole draw from both sets. These are sensitivity ranges, not confidence intervals.

Verify by explicitly enumerating pairs and by vector sums with the diagonal removed. Report all arms without selecting the best lag or crop. No shifts, significance claims or new thresholds. The noise background has the generator's projection and filter. Any shared profile could arise from acquisition, windowing, signal preparation or the representation. Lack of a shared signed shape does not exclude other nuisance structure. Use less than one CPU minute, no new waveforms or model runs.
