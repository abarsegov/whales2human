# Peleng · S50 · Moving four pulses did not reproduce the contrast from deleting them

**27 December 2026 UTC · Frozen WhAM · Synthetic recordings · Proximity and remote-versus-omission claims stopped**

When the four neighboring pulses were moved as a group, neither comparison with their original placement met the joint size and reproducibility criteria in any of the 24 scenes. In contrast, removing them from the original placement changed the displacement response in **23 of 24** scenes. The response in either remote arrangement also predicted the response in the original arrangement in **23 of 24** scenes, across both receivers and all three readouts tested for forecasting.

Deleting the remote groups gave a less consistent result. The two remote-versus-omitted contrasts passed together in 23 scenes near the reference but only **11** across both analysis regions, below the required 20. There is no evidence here of a discrete unit or of exact invariance to placement.

[Plan](https://github.com/abarsegov/whales2human/blob/a0dc9a39a11d402a1a7006f9b2140e9b4325f032/experiments/wham-units/s50-plan.md) · [Pre-study timing correction](https://github.com/abarsegov/whales2human/blob/05ed392f848fd5c3730fe67228fbb108ac4e6fbf/experiments/wham-units/s50-amendment.md) · [Frozen implementation](https://github.com/abarsegov/whales2human/commit/564b756baadfb8c6d20cba4fc172b7b98715de17) · [Decisions](s50-gates.json) · [By scene](s50-draws.csv) · [All axes](s50-summary.csv) · [Ledger](s50-ledger.json)

## Paired shift with constant pulse count

In [S49](s49-status.md), removing the first four pulses changed the residual response to moving the fifth. The comparison also changed the count and energy. S50 tests whether moving the same four pulses away while keeping them in the recording changes the response. There is no sixth pulse. Five series per draw each have an empty reference time near 3, 4.5, 6, 7.5 and 9 s with independent jitter of ±40 ms. Relative to each reference, the first four waveforms in Local are centered at −600, −480 ± f, −360 and −240 ms. Move the fifth waveform between −120 ± n ms, using identical positions and waveforms across the four states. Offsets f and n have independent signs and uniform integer magnitudes of 320–640 native samples at 16 kHz. This moves the fifth waveform 40–80 ms. Repeat the movement across all five series together.

| State | Group of four relative to the reference | Count in recording |
| --- | --- | ---: |
| Local | −600 to −240 ms | 25 |
| Early | Move 300 ms earlier to −900 through −540 ms | 25 |
| Late | Move 1140 ms later to +540 through +900 ms | 25 |
| Solo | Omit it | 5 |

The **engineering correction** before study generation shifted all series 120 ms earlier. The first dry run failed the crop support check because the original timing could put the last pulse beyond the shared interval. With the common reference origin at 48000 samples, every possible pulse center lies between 32960 and 159040 within the common 32000–160000 analysis interval, leaving room for its 192-sample half support. The correction changed no interval or decision. The failed dry run produced no study data.

Each of the two simulated receivers uses an independent noise realization and a different crop start. Reuse a receiver's noise across all its eight versions. In Matched, project the noise off the span of the movement and the three group trains simultaneously, since some placements can overlap between versions. This equalizes energy across all six populated versions. The energy decrease on deletion equals the known energy of the twenty omitted pulses. Raw uses the original noise. Comparisons across states, noise policies and receivers are paired. The **24 scenes** are the replicates.

## Fixed measurements and contrasts

Use C, the S44 projection of WhAM block 10, H, its first component, and A, the first acoustic power spectrum component. Pool population means and scales over eight versions and 459 frames separately per receiver, scene, noise and axis. Subtract the 25-frame [S45 acoustic prediction](s45-model.json) L from C to obtain R. Repeat with ordinary recording-specific normalization to obtain O. No reference times enter WhAM or the regression.

Full uses 435 central frames. Tail contains five 15-frame windows beginning at the frame closest to each reference, ties earlier. Each ends about 244 ms later. Its spectral windows do not touch either position of the moved pulse. Actual native waveforms are checked for equality between Early or Late and the corresponding Solo version over every spectral window needed by the Tail acoustic prediction, including its twelve past and twelve future frames. Other parts of the recordings differ.

A supplementary integer check enumerated all 6,405 allowed reference positions per receiver before scoring. Relative to its reference, every direct Tail spectral sample lies between −412 and +4312 native samples and every L12 input sample between −3756 and +7656. The nearest possible relocated waveform support, including neighboring series and pulse half width, is 8128 samples from the reference. The conservative separation is 472 samples (29.5 ms). The check uses the paired frame period of 1536/88200 s and the 16 kHz native grid separately. This is a test with known edits. Tail is anchored explicitly.

For each state and axis, subtract the original curve from its edited version to obtain displacement D. The contrasts are differences between two D curves divided by two.

| Contrast | First state | Subtract |
| --- | --- | --- |
| LEarly | Local | Early |
| LLate | Local | Late |
| Remote | Early | Late |
| LocalGap | Local | Solo |
| EarlyGap | Early | Solo |
| LateGap | Late | Solo |

An effect hits when the root mean square (RMS) on each receiver reaches .10 and the cosine similarity between receivers exceeds that after rotating E by +217 frames on Full or +30 on Tail by at least .30. Set both cosines to zero if either RMS is below 1e−10. Require both R and O and both noise conditions for each effect. Require both regions to pass in the same scene. The threshold is **20 of 24**.

- Persistence requires the four displacement effects together.
- Proximity requires LEarly and LLate together. Omission requires EarlyGap and LateGap together. Each claim also requires Remote to meet the Both criterion in at most three scenes. Early and Late can place a group in similar time ranges in adjacent series, so the control tests these two arrangements specifically.
- Failure to detect a contrast is insufficient to declare two responses equivalent.

## Direct forecasts

As in S49, predict the target displacement x from the source displacement y at the opposite receiver. Gain is one minus the ratio of squared prediction error to squared target norm, with denominator floored at 1e−12. Require positive gain in both directions, cosine advantage ≥.30 over the same rotations of the prediction, and reproducibility hits on source and target. Set cosine to zero for either norm below 1e−10. Do not fit a lag or scale. For each of the six pairs report C, R and O separately and jointly with the same noise, region and scene requirements.

The descriptive ratio q is one minus the mean product of the two within-receiver prediction errors divided by the mean product of the target displacements across receivers. Include it only when the denominator reaches .01. This statistic carries no decision threshold.

## Control results

All 24 scenes passed the joint A Full check. A displacement effects were below 1e−10 RMS on Tail, as were all six contrasts on A and L in both regions. These are expected from the positions of the edits and the shared linear prediction. The independent native replay confirmed that the altered fifth pulse was outside the direct spectral windows on Tail. Both remote versions matched Solo on the full acoustic support of its Tail prediction. These equalities are on the native grid before WhAM preprocessing.

Predict E's C from B's A under ordinary separate normalization. Each row averages the two versions within draw and then reports medians across draws for aligned Pearson correlation, rotated correlation and their paired difference. Wins count advantages ≥.40. Every row passed the required median aligned ≥.50, absolute median rotated ≤.10 and ≥20 wins. [Transfer results](s50-transfer.csv)

| Noise | State | Aligned | Rotated | Gap | Wins | Decision |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Matched | Local | 0.8568 | -0.0111 | 0.8710 | 24 | Pass |
| Matched | Early | 0.8504 | 0.0018 | 0.8465 | 24 | Pass |
| Matched | Late | 0.8520 | -0.0056 | 0.8647 | 24 | Pass |
| Matched | Solo | 0.7672 | 0.0037 | 0.7620 | 24 | Pass |
| Raw | Local | 0.8572 | -0.0135 | 0.8714 | 24 | Pass |
| Raw | Early | 0.8501 | 0.0016 | 0.8472 | 24 | Pass |
| Raw | Late | 0.8526 | -0.0058 | 0.8651 | 24 | Pass |
| Raw | Solo | 0.7667 | 0.0028 | 0.7597 | 24 | Pass |

## Registered effect counts

| Effect | Full | Tail | Both | Decision |
| --- | ---: | ---: | ---: | ---: |
| Local | 24 | 24 | 24 | Pass |
| Early | 24 | 23 | 23 | Pass |
| Late | 24 | 23 | 23 | Pass |
| Solo | 24 | 23 | 23 | Pass |
| LocalGap | 24 | 23 | 23 | Pass |
| EarlyGap | 17 | 23 | 17 | Fail |
| LateGap | 12 | 23 | 12 | Fail |
| LEarly | 0 | 0 | 0 | Fail |
| LLate | 0 | 0 | 0 | Fail |
| Remote | 0 | 0 | 0 | Fail |
| Persistence | 24 | 23 | 23 | Pass |
| Proximity | 0 | 0 | 0 | Fail |
| Omission | 11 | 23 | 11 | Fail |

Remote is a negative control. Its zero Both hits meet the separate ceiling of three. This alone does not satisfy either joint decision. LocalGap replicated the contrast between a series with close predecessors and the same series without them. The different questions posed by Proximity and Omission both failed.

### What limited detection?

The next table separates the amplitude and the aligned-versus-rotated cosine requirements. Counts retain both noise policies and both normalizations in a scene. The two columns can fail in different scenes. These breakdowns are descriptive.

| Contrast | Region | Size | Alignment | Joint |
| --- | ---: | ---: | ---: | ---: |
| LocalGap | Full | 24 | 24 | 24 |
| LocalGap | Tail | 24 | 23 | 23 |
| EarlyGap | Full | 17 | 24 | 17 |
| EarlyGap | Tail | 24 | 23 | 23 |
| LateGap | Full | 12 | 24 | 12 |
| LateGap | Tail | 24 | 23 | 23 |
| LEarly | Full | 0 | 16 | 0 |
| LEarly | Tail | 0 | 10 | 0 |
| LLate | Full | 0 | 18 | 0 |
| LLate | Tail | 0 | 14 | 0 |
| Remote | Full | 0 | 15 | 0 |
| Remote | Tail | 0 | 15 | 0 |
| Proximity | Full | 0 | 14 | 0 |
| Proximity | Tail | 0 | 7 | 0 |
| Omission | Full | 11 | 24 | 11 |
| Omission | Tail | 24 | 23 | 23 |

Both local-versus-remote contrasts missed the size requirement throughout. On Matched R, median Full RMS on B was .0647 for LEarly and .0676 for LLate. The size threshold was .10 on each receiver. Some alignment remained, so a failure to detect the registered difference leaves smaller effects open. For the two remote-versus-deletion contrasts the amplitude requirement limited the result on Full. A change restricted to some parts of a trace can have lower RMS when evaluated over all frames.

## Forecasts across independent receiver noise

Counts are for Both under both noise policies. Each individual axis and the intersection of all three require ≥20 scenes to pass. Source and target versions within a scene share clean waveforms, and prediction crosses receivers. [All prediction summaries](s50-forecast-summary.csv)

| Source | Target | C | R | O | All three |
| --- | ---: | ---: | ---: | ---: | ---: |
| Solo | Local | 23 | 5 | 0 | 0 |
| Solo | Early | 23 | 20 | 0 | 0 |
| Solo | Late | 23 | 22 | 0 | 0 |
| Early | Local | 23 | 23 | 23 | 23 |
| Late | Local | 23 | 23 | 23 | 23 |
| Early | Late | 23 | 23 | 23 | 23 |

Transfer among the three populated states passed all three axes jointly for every registered source to target pair. Transfer from Solo passed on C in all three cases. On R, the corresponding counts ranged from 5 to 22 and on O none passed. This sensitivity to normalization and to group deletion limits any interpretation of the residual. A successful forecast improves on zero change and need not be a close approximation under every norm.

### Forecast checks separately

Counts require both regions and policies. Positive gains and alignment require both directions. Both displacements requires reproducibility of source and target on the indicated axes. Joint is the intersection of the three conditions.

| Source | Target | Axis | Positive gains | Alignment | Both displacements | Joint |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Solo | Local | C | 24 | 23 | 23 | 23 |
| Solo | Local | R | 5 | 23 | 23 | 5 |
| Solo | Local | O | 0 | 23 | 24 | 0 |
| Solo | Local | Joint | 0 | 23 | 23 | 0 |
| Solo | Early | C | 24 | 23 | 23 | 23 |
| Solo | Early | R | 20 | 23 | 23 | 20 |
| Solo | Early | O | 0 | 23 | 23 | 0 |
| Solo | Early | Joint | 0 | 23 | 23 | 0 |
| Solo | Late | C | 24 | 23 | 23 | 23 |
| Solo | Late | R | 23 | 23 | 23 | 22 |
| Solo | Late | O | 0 | 23 | 23 | 0 |
| Solo | Late | Joint | 0 | 23 | 23 | 0 |
| Early | Local | C | 24 | 23 | 23 | 23 |
| Early | Local | R | 24 | 23 | 24 | 23 |
| Early | Local | O | 24 | 23 | 23 | 23 |
| Early | Local | Joint | 24 | 23 | 23 | 23 |
| Late | Local | C | 24 | 23 | 23 | 23 |
| Late | Local | R | 24 | 23 | 23 | 23 |
| Late | Local | O | 24 | 23 | 23 | 23 |
| Late | Local | Joint | 24 | 23 | 23 | 23 |
| Early | Late | C | 24 | 23 | 23 | 23 |
| Early | Late | R | 24 | 23 | 23 | 23 |
| Early | Late | O | 24 | 23 | 23 | 23 |
| Early | Late | Joint | 24 | 23 | 23 | 23 |

### Direct forecast values on Matched R

Medians across scenes. Lower columns take the lower direction in each scene before computing the median. Hits include the source and target checks within that row. Only eligible draws enter q.

| Noise | Axis | Source | Target | Region | Gain B | Gain E | Lower gain | Lower excess | q | n for q | Hits |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Matched | R | Solo | Local | Full | -0.0414 | 0.0991 | -0.1725 | 0.7213 | 0.4155 | 24 | 6 |
| Matched | R | Solo | Local | Tail | 0.2277 | 0.4075 | 0.1186 | 0.6666 | 0.6312 | 24 | 16 |
| Matched | R | Solo | Early | Full | 0.2419 | 0.3156 | 0.2045 | 0.7925 | 0.6863 | 24 | 20 |
| Matched | R | Solo | Early | Tail | 0.4383 | 0.5664 | 0.3892 | 0.7039 | 0.8097 | 24 | 23 |
| Matched | R | Solo | Late | Full | 0.3281 | 0.3994 | 0.2764 | 0.8021 | 0.7340 | 24 | 23 |
| Matched | R | Solo | Late | Tail | 0.5309 | 0.6008 | 0.4200 | 0.7062 | 0.8514 | 24 | 23 |
| Matched | R | Early | Local | Full | 0.5535 | 0.5509 | 0.4849 | 0.7944 | 0.9293 | 24 | 24 |
| Matched | R | Early | Local | Tail | 0.6335 | 0.6622 | 0.6040 | 0.7141 | 0.9683 | 24 | 23 |
| Matched | R | Late | Local | Full | 0.5170 | 0.5516 | 0.4612 | 0.7842 | 0.9129 | 24 | 24 |
| Matched | R | Late | Local | Tail | 0.6326 | 0.6624 | 0.5700 | 0.7233 | 0.9497 | 24 | 23 |
| Matched | R | Early | Late | Full | 0.6633 | 0.6526 | 0.6409 | 0.8193 | 0.9827 | 24 | 24 |
| Matched | R | Early | Late | Tail | 0.7194 | 0.7418 | 0.7053 | 0.7260 | 0.9914 | 24 | 23 |

### Residual effect sizes under Matched noise

Medians across scenes. The excess is calculated within each scene before taking its median. Hits here are per row, before joining conditions.

| Axis | Effect | Region | RMS B | RMS E | Cosine | Shifted | Excess | Hits |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| R | Local | Full | 0.3476 | 0.3587 | 0.8044 | -0.0070 | 0.8214 | 24 |
| R | Local | Tail | 0.6179 | 0.6436 | 0.8468 | 0.1362 | 0.7409 | 24 |
| R | Early | Full | 0.3760 | 0.3845 | 0.8286 | -0.0022 | 0.8369 | 24 |
| R | Early | Tail | 0.6731 | 0.6945 | 0.8639 | 0.1364 | 0.7383 | 24 |
| R | Late | Full | 0.3827 | 0.3904 | 0.8386 | -0.0051 | 0.8420 | 24 |
| R | Late | Tail | 0.6922 | 0.7167 | 0.8660 | 0.1405 | 0.7531 | 23 |
| R | Solo | Full | 0.5131 | 0.5265 | 0.8667 | -0.0030 | 0.8649 | 24 |
| R | Solo | Tail | 0.8773 | 0.8777 | 0.8916 | 0.1567 | 0.7281 | 23 |
| R | LocalGap | Full | 0.1410 | 0.1438 | 0.7743 | 0.0033 | 0.7711 | 24 |
| R | LocalGap | Tail | 0.1918 | 0.1864 | 0.8714 | 0.1146 | 0.7722 | 23 |
| R | EarlyGap | Full | 0.1134 | 0.1092 | 0.7676 | 0.0066 | 0.7727 | 18 |
| R | EarlyGap | Tail | 0.1432 | 0.1473 | 0.8599 | 0.1070 | 0.7300 | 23 |
| R | LateGap | Full | 0.1061 | 0.1063 | 0.7573 | 0.0070 | 0.7559 | 13 |
| R | LateGap | Tail | 0.1348 | 0.1381 | 0.8262 | 0.0964 | 0.7124 | 23 |
| R | LEarly | Full | 0.0647 | 0.0662 | 0.4111 | 0.0018 | 0.4199 | 0 |
| R | LEarly | Tail | 0.0705 | 0.0775 | 0.5585 | 0.0115 | 0.5409 | 0 |
| R | LLate | Full | 0.0676 | 0.0701 | 0.4740 | 0.0078 | 0.4602 | 0 |
| R | LLate | Tail | 0.0760 | 0.0793 | 0.6306 | -0.0153 | 0.6231 | 1 |
| R | Remote | Full | 0.0411 | 0.0360 | 0.3692 | 0.0308 | 0.3492 | 0 |
| R | Remote | Tail | 0.0515 | 0.0428 | 0.4681 | -0.0116 | 0.4435 | 0 |
| O | Local | Full | 0.3308 | 0.3422 | 0.8127 | -0.0055 | 0.8223 | 24 |
| O | Local | Tail | 0.5872 | 0.6094 | 0.8591 | 0.1354 | 0.7493 | 24 |
| O | Early | Full | 0.3456 | 0.3540 | 0.8281 | -0.0015 | 0.8336 | 24 |
| O | Early | Tail | 0.6105 | 0.6416 | 0.8638 | 0.1346 | 0.7425 | 23 |
| O | Late | Full | 0.3572 | 0.3634 | 0.8461 | -0.0063 | 0.8438 | 24 |
| O | Late | Tail | 0.6461 | 0.6632 | 0.8736 | 0.1429 | 0.7511 | 23 |
| O | Solo | Full | 0.6903 | 0.7002 | 0.8143 | -0.0059 | 0.8168 | 24 |
| O | Solo | Tail | 1.0725 | 1.0939 | 0.8230 | 0.0665 | 0.7476 | 24 |
| O | LocalGap | Full | 0.2399 | 0.2437 | 0.7823 | -0.0016 | 0.7782 | 24 |
| O | LocalGap | Tail | 0.2828 | 0.2876 | 0.7306 | 0.0805 | 0.6785 | 24 |
| O | EarlyGap | Full | 0.2191 | 0.2262 | 0.7892 | -0.0042 | 0.7905 | 24 |
| O | EarlyGap | Tail | 0.2724 | 0.2791 | 0.7402 | 0.0867 | 0.6994 | 24 |
| O | LateGap | Full | 0.2178 | 0.2237 | 0.7932 | 0.0014 | 0.7952 | 24 |
| O | LateGap | Tail | 0.2749 | 0.2798 | 0.7465 | 0.0833 | 0.7064 | 24 |
| O | LEarly | Full | 0.0598 | 0.0638 | 0.3740 | -0.0058 | 0.3793 | 0 |
| O | LEarly | Tail | 0.0585 | 0.0653 | 0.3695 | 0.0561 | 0.3048 | 0 |
| O | LLate | Full | 0.0651 | 0.0651 | 0.4350 | 0.0055 | 0.4373 | 0 |
| O | LLate | Tail | 0.0686 | 0.0726 | 0.4484 | 0.0395 | 0.4522 | 0 |
| O | Remote | Full | 0.0424 | 0.0371 | 0.4589 | 0.0149 | 0.4266 | 0 |
| O | Remote | Tail | 0.0532 | 0.0446 | 0.5517 | -0.0145 | 0.4731 | 0 |

## Additional audit after scoring · Level at the codec input

Equal native energy does not guarantee equal level at the frozen codec. The pinned adapter resamples the ten-second crop from 16 to 44.1 kHz, removes the mean, scales to RMS .05 and then limits the maximum absolute sample to .99 by rescaling the whole crop if necessary. **All 768 inputs reached this peak limit.** For these inputs the net scale is .99 divided by the centered peak. A relocated pulse can attain a different sampled peak because it meets a different part of the noise and resampling grid. Thus neither matching native energy nor sharing noise within a receiver controls the final scale exactly.

This diagnostic was added after the registered results. It makes no new pass decision. [Independent preprocessing replay](s50-levels.py) uses a centered polyphase convolution with explicit delay compensation. On the separate engineering case it matched the pinned resampler within 2.8e−16 and produced exactly the same float32 codec input. It verified all study input digests and checked the five windows −190 through −50 ms relative to the references. These enclose the displaced fifth waveforms, excluding neighbors. For each fixed displacement and noise, the resampled windows were identical across contexts **before** common centering and level control. The codec input windows after level control differed.

Relative to Local within each version, gain change is the fractional change in net scale. Local difference is the norm of the change in the input windows divided by the Local norm. For each scene average over both receivers and both edit positions, then take medians over 24 scenes. The last column is the largest single difference across the 96 paired versions per row. [Level summaries](s50-level-summary.csv)

| Noise | State | Peak limited out of 96 | Gain change % | Absolute change % | Local difference % | Largest local difference % |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Matched | Local | 96 | 0.000 | 0.000 | 0.000 | 0.000 |
| Matched | Early | 96 | 0.183 | 0.984 | 0.984 | 4.003 |
| Matched | Late | 96 | -0.077 | 0.846 | 0.846 | 3.947 |
| Matched | Solo | 96 | 1.636 | 1.636 | 1.636 | 7.421 |
| Raw | Local | 96 | 0.000 | 0.000 | 0.000 | 0.000 |
| Raw | Early | 96 | 0.164 | 0.928 | 0.928 | 4.079 |
| Raw | Late | 96 | -0.083 | 0.824 | 0.824 | 4.176 |
| Raw | Solo | 96 | 1.665 | 1.665 | 1.665 | 7.473 |

These changes are small but systematic enough to matter as a possible confound. The diagnostic does not establish their contribution to the WhAM effect. The [exhaustive clock check](s50-geometry.py) tests native support. It does not remove global normalization effects.

## Implications

The response to moving the fifth pulse was predictable across the three equally populated arrangements. The change after deletion cannot be attributed solely to immediate neighbors on this evidence. Deletion altered density, energy and input scaling. Differences below the registered size criterion remain possible. A follow-up should fix the peak and local waveform delivered to the codec across contexts, and verify them before encoding. Isolating a response to context would still require separate evidence to support a discrete unit over a continuous change.

## Reproducibility and limits

The test used PCG64 namespace 26122750. A separate four-encode engineering test verified that changing the other input in the batch did not change the repeated response. The 768 study inputs were distinct from one another, the engineering inputs and the 18,994 earlier input identities checked. Collection took 425.53 s. Maximum errors in clean pulse energy and the repeated projection calculations were approximately 3.331e-16 and 2.798e-14. For each draw and receiver, add back the missing clean pulse energies for each deletion, then take the range across versions divided by their mean. The maximum over all Matched crops was 4.514e-16. For Raw the median across draws of the larger receiver discrepancy was 0.490%, with maximum 0.892%.

An independent implementation reconstructed all native waveforms with direct least squares independent of the Gram solve for the Matched background. It checked times, edit support, energy, input digests and both spectral scores. Maximum pressure and spectral differences were approximately 7.119e-15 and 2.665e-15. Scalar verification of 5,760 effect rows and 1,728 direct forecasts gave maximum discrepancy 5.22e-15. Independent code recomputed the 384 transfer rows and all decisions. Separate checks covered 240 summaries, 888 per-draw outcomes, file identities and acoustic nulls. Budgets were one GPU hour, 30 CPU minutes of analysis and verification and 128 MiB of added files including the extracted bundle.

| Artifact | SHA-256 of original bytes |
| --- | --- |
| s45-model.json | `1e57f182e234cc0d81f6033fe34bdee9c15c3da7fdab6100f1698336cc4989ea` |
| s50-seal.json | `361de2a4a5a256d032626c22e01b62275d3b9cb10ee2dad25a4ca351a814f0e4` |
| s50-tracks.npz | `5ed9a28febf54ab591ead7edbaceb1aa3499571c84e08951cbc92c069740a2a4` |
| s50-ledger.json | `a7320775f3e422a4ce12acb9b9a0116a0178057d399ef4fcb5b710030d8df271` |

Extract the bundle without changing line endings. Run from that folder with assertions enabled. The tested environment used Python 3.10.10, NumPy 2.2.6, SciPy 1.15.3 and threadpoolctl 3.6.0.

```text
python -I -B s50_replay.py
python -I -B s50_verify.py
python -I -B s50_audit.py
python -I -B s50_check.py
python -I -B s50-diagnostics.py
python -I -B s50-geometry.py
python -I -B s50-levels.py
```

The archive supports input regeneration, spectral checks and numerical verification from stored projections. Re-encoding the waveforms requires the previous pinned engine, caches, inventories and local weights outside the archive. Input digests cannot establish independence from pretraining. W2, W v1.0 and all earlier stops stand. No field recordings or independent assessment data were accessed. An independent assessment through the coordinator is required for any field claim.
