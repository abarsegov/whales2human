# Peleng · S89 · Does a shift by whole codec strides restore localization?

30 December 2026 UTC · Prospective synthetic study

[S88](https://github.com/abarsegov/whales2human/blob/867ee31142228a226b058752109e7c04d68cb370/experiments/wham-units/s88-status.md) localized edits at fixed automatic times only at matched positions. A change of position by 1.92 s changed codec alignment and distance to the edges together. Test a balanced placement design. Also test whether similar events in two independent renderings can be recognized without a reference edit. No result on these data will establish discrete units or a field claim.

## Panel and geometry

Use the frozen S88 generator with fresh streams [26123089, draw, stream]. Keep all 24 draws with two contexts each. Draw 24 (zero based) is technical only. P changes four-band delays at 14 of the 30 events of B, split equally across signs. The other 16 retain the original pulses. S contains random-phase transients and N contains only noise in the interior. Two contexts share the 30 latent identities, with a new order, level, noise, pulse phases, edge packets and event schedule. Within a context B and P have identical nuisance variables. Do not use simulator boundaries, labels or identities to extract features, create scores or match across contexts.

Place the same 6.5 s interior in a ten-second signal, with fixed edge packets. Shift k by 10 ms units of 160 native samples or 441 converted samples. These are placement units. A codec stride is 768 converted samples. The four k in order are 0, 3, 256 and 259. Every source placement i is compared to the target given by changing its two index bits as follows.

| Name | XOR | Absolute shift | Absolute fractional stride to nearest grid |
|---|---:|---:|---:|
| Same | 0 | 0 | 0 |
| Short | 1 | 30 ms | 213/768 |
| Whole | 2 | 2560 ms | 0 (147 strides) |
| Long | 3 | 2530 or 2590 ms | 213/768 |

All arms use every source and target equally in each condition. Whole and Long have equal average displacement. Also check the two Long distances separately. Short changes the phase at both ends of the window. This does not prove that absolute position or a nonlinear context effect is irrelevant.

Keep the 459-frame S80 crop starting at min(96,14+round(441k/768)). Check the rational centers independently, exact alignment on the common Whole grid, the residual of every other pair, full interior support including the 45 ms pooling neighborhood of every eligible peak, exclusion of edge packets and alignment of converted and native guarded blocks. Require exact native samples and at most one adjacent float32 step and 10⁻⁷ after conversion. Freeze all 768 inputs before collection. Exclude known native inputs and schedules through S88 and converted hashes inventoried since S80. No repeat run of earlier panels.

## Blind measures

Use W v1.1, the same frozen S88 weights, peak detectors and S61 contrasts. H (primary) and D use block 10 and codec features at WhAM detections. J and K are the same features at native acoustic detections. U and L use the matched four-band energy centroids and broad two-band lag at acoustic detections. No training, layer search or change in pooling. Extract all peaks separately. Save anonymous scores and counts under a hash lock before using truth. For each detector require exactly 30 detections within 35 ms of the corresponding events, no extras, across all P, B and S views. An incomplete draw fails every test for that detector. Count N with ≥30 detections in all eight views. Never fill missing observations.

**Paired intervention.** Within each context take automatic B peaks at k=0 as a single common clock for all placements and all three signal conditions. Compare P at source i with B at target j in native time order. For a negative control replace P with S. Use S88 Rel, the median absolute change in the 29 Euclidean distances from this event to the others divided by the largest distance on either side, and Direct, the norm of the vector change divided by the largest vector norm on either side. Use the shared coordinate system of each arm. Quantize all normalized scores to 10⁻⁸ with ties to even. A zero denominator means ties.

**Across recordings without a paired edit.** Use only one signal condition at a time and each recording's own automatic peaks. For P, B and S separately lock the full matrix of cross-context Euclidean distances from the 30 source events in one rendering to all 30 target events in the other. Normalize by the largest entry and quantize as above. No alignment by identity, labels, or source timestamps across recordings. After locking, ask for each query whether events of its own edit status rank closer than the other status within the query's sign. Include every candidate of the same sign, including the independently rendered instance of the same latent identity. Identity has no distinct pulse signature beyond sign and role. This is a geometry test against synthetic classes. The statuses are fictitious in B and S conditional on sign. A positive result cannot distinguish categories from a nonlinear continuum.

## Evaluation and refusal

Eight views per condition are ordered by source placement then source context. The 112 paired comparisons per view compare each edit with every same-sign anchor. The cross-recording test uses 30 × 7 × 8 = 1,680 comparisons inside each view. Half credit for ties. After locking use true identity solely to evaluate the same comparisons across views. A score passes a draw with ≥75% AUC in every view and ≥50% of the same comparisons strictly correct in all eight. For paired localization both scores must pass on the same draw. Dependence is handled by counting whole draws only.

For each arm require at most one noise draw and at most one successful draw for each negative control by score and placement pairing. Require ≥20 successful draws of 24 and a one-sided exact 95% lower bound above 0.5 for a supported test. Require U to pass the paired test on the same ≥20 draws across all four conditions with clean controls. This is the calibration gate. Require H Same to pass with clean H controls.

**Primary rule.** On the same ≥20 draws require H Same and Whole to pass, and the mean Whole AUC to exceed each of Short, Long at 2530 ms and Long at 2590 ms by ≥0.15 for both scores. For each Long comparison restrict Whole to those same source views. Also require ≤4 H successes each on Short and Long. This supports phase sensitivity for these shifts only. Count a shared response if D independently meets the same rule with ≥20 primary successes in common. Report J, K, U and L separately. Without the contrast retain only the observed per-condition results. No substitution by another arm.

Report cross-recording P separately. Require the same ≥20 draws across all four placements with clean controls, calibrated by U meeting that cross-recording requirement and the paired calibration. A failed test does not establish the absence of units. Report every arm and control. No multiplicity search, unregistered decision or claim of model advantage.

## Verification and budget

One preflight ≤1,500 s. One checkpointed GPU collection ≤3,600 s. One blind lock and one score. Verify engineering examples before freeze. After collection check all tensor hashes and peak tracks, direct sinusoid reconstruction, alternative feature extraction and score construction, all evaluations and gates independently. Tolerance 10⁻¹⁰ in normalized scores. Log adjacent integer discrepancies only if both values lie within that tolerance of the same rounding boundary. Require exact standard replay of the lock and outputs from the extracted archive. Allow 180 CPU minutes for analysis and verification including replay, and 6,500 MiB additional retained space on E. Stop on integrity, budget, incomplete collection or audit failure. No adjustments after opening results. No field signals, hidden checks or external assessment materials. All earlier holds stand. Field claims require an independent closed evaluation through the coordinator.
