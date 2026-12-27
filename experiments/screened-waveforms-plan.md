# Do the five candidate waveforms match the earlier clicks in order?

27 December 2026 UTC · Post hoc measurement diagnostic. The [T-1647 veto](return-search.md) on one forward series in sw143a clip 5 is known. This plan precedes any pulse-shape comparisons. The only question here is whether the **particular order** is recoverable from short waveforms when matching can no longer use the inter-click gaps.

## PU-01 · Is a shape check possible?

Use the exact screened candidate and the one louder earlier extracted sequence identified by [RS-04](return-screen.py). The ordered pair is fixed by the original detector's equal count, lag, relative level and interval rules. Do not manually select or correct peaks. Require exactly one such earlier louder sequence, ten distinct peak indices and complete, disjoint 5 ms windows at the native detector centers. Verify 60 kHz mono. Count raw near-full-scale samples (absolute amplitude ≥0.999), flag clipping as a limitation. Retain only aggregate metrics. Stop if identification or coverage fails.

## PU-02 · Primary comparison and synthetic checks

Use the T-1647 zero-phase fourth-order 2–24 kHz Butterworth waveform. Take 180 samples [−90,+90) around each center. Subtract each window mean and scale to unit norm. For each of the 25 possible pairings record the largest absolute cross-correlation over integer lags from −45 to +45 samples (±0.75 ms), using zeros outside the window and full-window normalization. Every pair gets its own lag and polarity. No inter-click timing or relative levels enter the score. [Earlier signed waveform work](late-replica-plan.md) concerned paired tags on 20 May, a different date. Compare the mean of the five chronological pairings with all 119 other bijections. Compute both by direct correlation and zero-padded Fourier correlation. Report ties within 1e−10.

To flag a strong order-specific replica, require unique first rank, a margin ≥0.02 in mean correlation over the best wrong order, median chronological correlation ≥0.70, at least four ≥0.60, and all five best signed correlations with the same polarity. These are conservative descriptive screens. There is only one selected example. This comparison is neither an exchangeable permutation test nor a general echo detector.

Before interpreting the real comparison, verify exact copies, sign inversion and a one-position cyclic permutation of the earlier snippets. Use 100 synthetic copies of these same earlier snippets with 10 dB energy ratio to independently phase-scrambled noise of each snippet's own spectrum, NumPy default_rng(143508) in trial then click order. Hold DC and Nyquist phases fixed. Require ≥95/100 unique first ranks for the known order. Report full screening counts too. These artificial cases check distinguishability of the reference shapes at high signal-to-noise ratio. They do not represent a propagation model. An uninformative control blocks a positive reading.

## PU-03 · Challenges

For the primary data, drop each corresponding pair once and check if the remaining identity pairing is uniquely first of 24. Repeat the full comparison with 300 samples [−150,+150), same lag limits and common broad filter. Require every omission to stay first and the longer window to pass the same primary shape screen. No alternative bands or selected lags. If the check fails, report where. Even success does not establish a physical path, an individual, or a missing response. On a mono recorder, propagation, changes of orientation, clipping, background, overlapping pulses and similar pulses from one source can all affect this comparison. Do not change any T-1647 or T-3679 decision.
