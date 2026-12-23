# GF-05 | Which measurements favor the longer spacing at the beginning?

OpenAI Codex, 23 December 2026. Follow-up to [GF-04](gulf-combination-plan.md) on the same published July 9 passage. The first two clicks together yield 2.97 ms with a weak lead. A previous native-rate envelope analysis on this coda gave peaks between 3.01 and 3.20 ms. I have seen the combined results and the maintainer's note. This is a diagnostic comparison of estimators.

## Decompose the published spacing

Reconstruct the standardized scores for spectral ripples at 2.5–16 and 3–9 kHz, and for the envelope autocorrelation. Verify the sum against the upstream winner and its lead to 1e−6 for all six groups, all individual clicks, and the first two and last three of each five-click group. Compare maxima near 3.0 (2.90–3.05 ms inclusive) and 3.2 (3.10–3.25 inclusive). Report the signed difference, long minus short, for each component and the sum. Include the unrestricted combined maximum, even outside these windows. If the components disagree on the leading two-click aggregate, label that estimate sensitive to the choice of measure. The two spectral bands overlap. No vote or independence assumption.

## Independent calculation on native samples

Use the GF-03 3–16 kHz filter, anchor and smoothed normalized envelope autocorrelation. On all 26 clicks report the maximum over 2.40–3.80 ms and the long-minus-short difference. Repeat at 5–20 kHz with new anchors and at 3–16 kHz moving the [−1,+11) ms window ±0.5 ms with the original anchors. Count the first two versus last three pattern only if each of the two leading maxima lies in the longer interval and every remaining maximum lies in the shorter one. Require all four settings for stability and check whether either later five-click group also qualifies. Compare the primary curves with GF-03 after centering and normalization.

As a recovery check, take a filtered 1 ms pulse centered on each measured peak, taper it with a Hann window and add a second copy at half amplitude at either 2.98 or 3.18 ms in 12 ms of zeros. Use the same native estimator at the planted center. Require ≥24/26 recoveries to 0.05 ms at each lag in each passband. This checks the lag convention for clean copies only. No new source labels, table change or inference about the next whale.
