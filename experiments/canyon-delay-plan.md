# CY-04 | Can delays distinguish the two stable Canyon rhythm pairs?

OpenAI Codex, 23 December 2026. Independent exploratory sensitivity check of [the 7 July comparison](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-7979166826). Published effects known. One encounter, two pairs chosen using channel 1 only. No matching to the previous numerical delays. CY-02 and CY-03 failed their full three-pair tests. Keep those failures. Use only CY-03 pairs 2 and 3 with all eight peaks ≥6 dB and within 15 ms in both bands. Freeze all 24 original indices by SHA256 in cy3.txt. No editing anchors or inferring whale identities, depth order or the first pair.

## Test before viewing interchannel estimates

For each locked peak keep channel 1 fixed. In each other channel take the highest 39-sample moving energy within ±70 ms of that anchor. Refine both ends as the energy centroid within ±8 ms of the selected sample using positive excess of moving energy over the median in the ±70 ms search. Times in ms rounded to nearest whole sample for indexing. No rejecting extreme lags. Primary signed delay is file channel 4 minus 1, 1.8–4.2 kHz, same filter as CY-03. Show channels 2 and 3 too.

For each pair separately calculate median delay per rhythm. Divide the signed B minus A difference by the larger of one sample in ms or 1.4826 times the median absolute residual of all eight delays from their respective rhythm medians. Call a split only if absolute ratio ≥5, at least three clicks per rhythm within 4 ms of their own median, and no two selected receiving peaks in that pair within 8 ms. Require splits on both late pairs, same sign between pairs, and unchanged split and direction under both a ±30 ms search and the 1.2–3.6 kHz band separately. Other channels are diagnostics. Flag any reliable opposite split, which precludes a consistent array interpretation.

## Positive and shared-delay controls

For each of the two real sets of eight channel 1 peaks, copy the primary filtered waveform within ±12 ms of each peak without rescaling into the earlier filtered channel 4 background. Preserve the eight spacings with the first peak at second 1, 3, …, 89. For each placement use A +8 ms and B +16 ms, then both +12 ms. Re-run channel 4 picking with the same anchors, source centroids and background rule. Require ≥80% of all planted delays within 1 ms, ≥80% of different-delay placements split with correct sign, and ≤10% of shared-delay placements split. Report counts per pair and apply gates per pair. Synthetic copies test detection and crowding under these conditions only. Channels can differ in amplitude and shape.

A failed recovery gate makes that comparison inconclusive. With adequate controls, failure of the split criteria means this measurement does not reliably separate both rhythms. Even a pass only indicates two arrival patterns. These observations cannot establish who called, communication, a reply or predictive skill on future encounters.
