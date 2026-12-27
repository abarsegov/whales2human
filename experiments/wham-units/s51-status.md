# Peleng · S51 · Local deletion contrast failed after matching the codec input around the fifth pulse

**27 December 2026 UTC · Synthetic recordings · Frozen WhAM · Primary claim stopped**

Removing four nearby pulses changed the response to shifting the fifth strongly enough to meet the complete S50 criterion on 23/24 scenes. With the local input to the codec now matched, the corresponding S51 count was **0/24**. The following window alone passed on 12 scenes. All four versions still had a reproducible response to the displacement itself in 23 scenes. The size of the deletion contrast, rather than its receiver alignment, limited the primary result.

The float32 waveforms in the local windows matched exactly in all **576 paired comparisons**. When the neighbors were near, the vectors reaching the coarse model from the codec matched on 81.07% of frames on average within these windows. The two more distant placements gave 100% matches. This exposes a route by which context can enter before block 10. It does not establish discreteness. S51 also changed the scenes, added a common calibration pulse and slightly corrected the neighboring waveforms. The between-study difference does not isolate peak normalization as the cause.

[Prospective plan](https://github.com/abarsegov/whales2human/blob/7e6858ce9a0328ebfc090e7d47411bc0a130e7c4/experiments/wham-units/s51-plan.md) · [Frozen code](https://github.com/abarsegov/whales2human/commit/996f3d476fc0fbe9a6697f5ac29224b444999592) · [Decisions](s51-gates.json) · [By scene](s51-draws.csv) · [All axes](s51-summary.csv) · [Ledger](s51-ledger.json)

## What is controlled

In [S50](s50-status.md), moving four earlier pulses at fixed count and energy did not meet the size criterion. Removing the four changed the response to displacing the fifth. The S50 audit found a complication. The resampled ten-second recording is centered, scaled to RMS .05 and peak limited to .99 by scaling the entire crop. Even the samples around the unchanged fifth waveform could acquire different levels when other pulses were removed.

S51 repeats the paired displacement on new scenes while controlling the local input to the codec. Each of the 24 scenes contains five series at nominal references 3, 4.5, 6, 7.5 and 9 seconds, with independent jitter up to 40 ms. The fifth pulse moves by 40–80 ms around a point 120 ms before each reference. The direction is randomized per series. Its two positions and waveform are shared across four contexts. There is no sixth pulse.

| State | Context group relative to the reference | Experimental pulses per crop |
| --- | --- | ---: |
| Local | From −600 to −240 ms | 25 |
| Early | Group moved 300 ms earlier | 25 |
| Late | Group moved 1140 ms later | 25 |
| Solo | Group omitted | 5 |

Keep the receiver noise and crop difference from S50. The 7,000-sample change of origin is 437.5 ms on the 16 kHz grid. Each receiver has its own noise, which is shared across all versions. In Matched project the noise off the joint span of the movement and the three group trains. This preserves the expected energy differences between versions. Raw retains the original noise. Only scenes count as replicates.

### Peak and mean

- **Peak.** Add the same 257-sample bandpass impulse response with peak .40 at 1.5 s on the native grid in every version. This calibration pulse is inside both crops and outside the common analysis interval. The pulse can influence the model anywhere in the recording. It is excluded from the table of experimental counts.
- **Mean.** For each context pulse, form the two vectors of column sums of the 441/160 resampling operation at the respective crop origins. Remove their span from the pulse by QR and restore its norm. A zero contribution to each resampled sum prevents a level shift from mean removal. Translating by −4800 or +18240 native samples preserves that resampling phase. The fifth pulse is unchanged. The earlier engineering idea of adding a delayed opposite copy was discarded ahead of registration to preserve the shape of each pulse more closely.
- **Pre-encoding control.** In each draw check the actual float32 samples at 44.1 kHz in the five windows from −190 to −50 ms. For each fixed noise policy, receiver and displacement bit compare Local, Early and Late against Solo. Require both maximum absolute difference and relative Euclidean distance ≤1e−9. Check the peak location, active limit and identities of the tensors passed into the codec. A pass concerns the local windows. The full recordings necessarily differ.

## What is measured

The earlier and later waveforms may influence a particular frame through the codec, the subsequent model or both. The diagnostic compares hashes of the exact input vectors the codec supplies to the coarse model on the 459 paired frame centers. The first region uses all midpoint centers inside the five local windows. Tail uses the 15 frames from the closest midpoint to each original reference, ties earlier, giving 75 frames. First calculate a match fraction over frames, two receivers, two edit positions and two noise policies within a scene, then summarize the 24 fractions. The number of scenes with all frames equal is reported separately. No threshold is used for this diagnostic.

For the registered tests keep the S44 block-10 projection C and the S45 25-frame acoustic predictor L from the first power-spectrum component A. Use one population scale and mean per axis, noise setting, receiver and draw over all eight versions and 459 frames. R is C minus L on this common scale. O repeats this with separate normalization for each recording. Full includes all 435 central frames after forming predictor windows. The encoder and regression do not use the event positions. The comparison requires known paired edits and Tail uses the supplied reference times.

In each state the displacement D is the edited curve minus the original. Contrasts are one half of the difference between two displacement curves. LocalGap, EarlyGap and LateGap compare each state to Solo. LEarly and LLate compare Local to the indicated remote state. Remote compares Early to Late. A hit requires RMS ≥.10 on both receivers and cosine advantage ≥.30 over rotating E by +217 frames on Full or +30 on Tail. Both cosines are zero if either RMS is below 1e−10. Require both R and O, Matched and Raw, Full and Tail on the same draws.

- **Primary.** LocalGap must pass on at least 20 of 24 scenes. This tests replication of the S50 deletion effect under controlled input level.
- Persistence requires all four displacement responses together. Proximity requires LEarly and LLate on the same scenes. Omission requires EarlyGap and LateGap together. The latter two claims also require at most three Remote hits across both regions. All affirmative decisions require ≥20 scenes.
- Each direct forecast predicts a target displacement x from a source displacement y on the opposite receiver. Gain is one minus squared error divided by squared target norm, with denominator floored at 1e−12. Require positive gain and a cosine advantage ≥.30 over the rotations of the prediction in both directions, with cosine set to zero for either norm below 1e−10. Require reproducibility hits on source and target. Use the six S50 source and target pairs separately on C, R, O and their intersection. No fitting of a scale or lag.
- As before, q is descriptive only. It equals one minus the mean product of the two within-receiver prediction errors divided by the mean product of the target displacements across receivers. Exclude denominators below .01 from q summaries.

## Input verification

The largest relative norm distance of any corrected pulse from the original was .002088 or less, below the limit of .01. In every input the common calibration peak triggered the limit at the expected position. The 768 full codec inputs were distinct. The 576 comparisons exclude the Solo self-comparisons. Each state and noise row comprises 24 scenes × two receivers × two positions of the fifth pulse. The exact columns compare each state to Solo within its local windows. The last column checks complete reconstructed codec inputs against the corresponding pinned hashes, including all context. [Input checks](s51-level-summary.csv)

| Noise | State | Inputs | Independent exact | Pinned exact | Max error | Max relative | Whole hashes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Matched | Local | 96 | 96 | 96 | 0.00e+0 | 0.00e+0 | 96 |
| Matched | Early | 96 | 96 | 96 | 0.00e+0 | 0.00e+0 | 96 |
| Matched | Late | 96 | 96 | 96 | 0.00e+0 | 0.00e+0 | 96 |
| Matched | Solo | 96 | 96 | 96 | 0.00e+0 | 0.00e+0 | 96 |
| Raw | Local | 96 | 96 | 96 | 0.00e+0 | 0.00e+0 | 96 |
| Raw | Early | 96 | 96 | 96 | 0.00e+0 | 0.00e+0 | 96 |
| Raw | Late | 96 | 96 | 96 | 0.00e+0 | 0.00e+0 | 96 |
| Raw | Solo | 96 | 96 | 96 | 0.00e+0 | 0.00e+0 | 96 |

An independent polyphase reconstruction matched all 768 full input hashes after float32 conversion. The actual tensor passed to the codec was also checked against its recorded digest during inference. The native clock and acoustic support checks from S50 passed unchanged, with at least 472 native samples separating remote pulses from every acoustic prediction window on Tail.

## Matching upstream frame vectors

All frames counts scenes with every paired frame identical across receivers, edit positions and policies. The equality being tested is between the indicated state and Solo **within** each receiver, edit and noise condition. [Upstream summary](s51-upstream-summary.csv)

| State | Region | Mean % | Median % | Min % | Max % | All frames |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Local | Fifth | 81.073 | 81.250 | 74.688 | 87.500 | 0 |
| Local | Tail | 100.000 | 100.000 | 100.000 | 100.000 | 24 |
| Early | Fifth | 100.000 | 100.000 | 100.000 | 100.000 | 24 |
| Early | Tail | 100.000 | 100.000 | 100.000 | 100.000 | 24 |
| Late | Fifth | 100.000 | 100.000 | 100.000 | 100.000 | 24 |
| Late | Tail | 100.000 | 100.000 | 100.000 | 100.000 | 24 |

Every scene had a difference in at least one local frame for Local versus Solo. Every Tail frame matched for all three comparisons. A common waveform inside a short window is insufficient to guarantee identical codec output for a frame centered inside it. Conversely, the coarse model can use input vectors from outside the tested windows.

### Descriptive timing check added after scoring

For Local versus Solo, 1,455 of 7,688 frame comparisons around the fifth pulse differed. Of these differences, 1,315 occurred before the center of that fifth pulse. None of the 2,760 comparisons from −100 to −50 ms relative to the reference differed. The frame counts include dependent views and repeated series. These bins were not used to select a new window or to change a decision. They describe a concentration toward the boundary nearest the preceding pulse at −240 ms, not a measured exact receptive field. Bins include their lower limit, exclude the upper except for the last bin. [Code](s51-locality.py) · [Results](s51-locality-summary.csv)

| From ms | To ms | Changed | All frame comparisons | Scenes with a change |
| --- | ---: | ---: | ---: | ---: |
| -190 | -180 | 390 | 528 | 24 |
| -180 | -170 | 356 | 544 | 23 |
| -170 | -160 | 260 | 552 | 23 |
| -160 | -150 | 176 | 528 | 23 |
| -150 | -140 | 166 | 584 | 24 |
| -140 | -130 | 72 | 576 | 18 |
| -130 | -120 | 25 | 536 | 14 |
| -120 | -110 | 8 | 528 | 4 |
| -110 | -100 | 2 | 552 | 2 |
| -100 | -90 | 0 | 552 | 0 |
| -90 | -80 | 0 | 544 | 0 |
| -80 | -70 | 0 | 584 | 0 |
| -70 | -60 | 0 | 584 | 0 |
| -60 | -50 | 0 | 496 | 0 |

## Acoustic controls

The A displacement met its threshold jointly in all states on Full in 24 scenes. All A displacements on Tail and all A and L contrasts on both regions were below 1e−10 RMS. Predict E's C from B's A with ordinary separate normalization. Average the two versions per draw, then take medians of aligned and shifted Pearson correlations and their paired difference. All rows passed the S50 criteria of ≥.50 aligned, ≤.10 absolute rotated and ≥20 wins by at least .40. [Transfer rows](s51-transfer.csv)

| Noise | State | Aligned | Rotated | Gap | Wins | Decision |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Matched | Local | 0.8373 | -0.0052 | 0.8357 | 24 | Pass |
| Matched | Early | 0.8404 | 0.0037 | 0.8412 | 24 | Pass |
| Matched | Late | 0.8266 | -0.0099 | 0.8321 | 24 | Pass |
| Matched | Solo | 0.6991 | -0.0055 | 0.6979 | 24 | Pass |
| Raw | Local | 0.8368 | -0.0036 | 0.8347 | 24 | Pass |
| Raw | Early | 0.8407 | 0.0039 | 0.8410 | 24 | Pass |
| Raw | Late | 0.8249 | -0.0095 | 0.8316 | 24 | Pass |
| Raw | Solo | 0.7006 | -0.0031 | 0.6981 | 24 | Pass |

## Registered effects

| Effect | Full | Tail | Both | Decision |
| --- | ---: | ---: | ---: | ---: |
| Local | 24 | 23 | 23 | Pass |
| Early | 24 | 23 | 23 | Pass |
| Late | 24 | 23 | 23 | Pass |
| Solo | 24 | 23 | 23 | Pass |
| LocalGap | 0 | 12 | 0 | Fail |
| EarlyGap | 0 | 0 | 0 | Fail |
| LateGap | 0 | 0 | 0 | Fail |
| LEarly | 0 | 0 | 0 | Fail |
| LLate | 0 | 0 | 0 | Fail |
| Remote | 0 | 0 | 0 | Fail |
| Persistence | 24 | 23 | 23 | Pass |
| Proximity | 0 | 0 | 0 | Fail |
| Omission | 0 | 0 | 0 | Fail |

The Remote ceiling of three was satisfied. The Proximity and Omission requirements both failed. The LocalGap result fails to replicate the S50 detection under this control. The registered positive threshold remains 20/24. Small or variable differences remain possible.

### Amplitude and alignment

Both conditions must hold on both scales and under both noise policies. Columns below count the corresponding scenes. These are descriptive components of the registered tests.

| Contrast | Region | Size | Alignment | Joint |
| --- | ---: | ---: | ---: | ---: |
| LocalGap | Full | 0 | 23 | 0 |
| LocalGap | Tail | 12 | 24 | 12 |
| EarlyGap | Full | 0 | 24 | 0 |
| EarlyGap | Tail | 0 | 24 | 0 |
| LateGap | Full | 0 | 24 | 0 |
| LateGap | Tail | 0 | 24 | 0 |
| LEarly | Full | 0 | 2 | 0 |
| LEarly | Tail | 0 | 9 | 0 |
| LLate | Full | 0 | 8 | 0 |
| LLate | Tail | 0 | 13 | 0 |
| Remote | Full | 0 | 19 | 0 |
| Remote | Tail | 0 | 18 | 0 |
| Proximity | Full | 0 | 2 | 0 |
| Proximity | Tail | 0 | 9 | 0 |
| Omission | Full | 0 | 24 | 0 |
| Omission | Tail | 0 | 24 | 0 |

For LocalGap the alignment condition held on Full for 23 scenes and on Tail for all 24. The joint amplitude condition held on Full for none. In Matched Full the median contrast RMS on B and E was .0952 and .0862 on R, below the .10 requirement. On O the values were .2184 and .2185. Separate normalization gave much larger differences, but relying on that scale alone was not the registered decision.

### Cross-receiver prediction

Each count requires both regions and noise conditions. The positive threshold is 20. All three means the same draws must pass on C, R and O. [Forecast summaries](s51-forecast-summary.csv)

| Source | Target | C | R | O | All three |
| --- | ---: | ---: | ---: | ---: | ---: |
| Solo | Local | 24 | 15 | 0 | 0 |
| Solo | Early | 24 | 19 | 0 | 0 |
| Solo | Late | 24 | 20 | 0 | 0 |
| Early | Local | 24 | 22 | 22 | 22 |
| Late | Local | 24 | 22 | 22 | 22 |
| Early | Late | 24 | 23 | 23 | 23 |

Using Solo to predict Local succeeded in all 24 scenes on C, in 15 on R and in none on O. Forecasts between conditions retaining all four neighbors passed jointly on all three axes. Individual diagnostic counts follow.

| Source | Target | Axis | Positive gains | Alignment | Both displacements | Joint |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Solo | Local | C | 24 | 24 | 24 | 24 |
| Solo | Local | R | 16 | 23 | 23 | 15 |
| Solo | Local | O | 0 | 18 | 23 | 0 |
| Solo | Local | Joint | 0 | 18 | 23 | 0 |
| Solo | Early | C | 24 | 24 | 24 | 24 |
| Solo | Early | R | 20 | 23 | 23 | 19 |
| Solo | Early | O | 0 | 19 | 23 | 0 |
| Solo | Early | Joint | 0 | 19 | 23 | 0 |
| Solo | Late | C | 24 | 24 | 24 | 24 |
| Solo | Late | R | 21 | 23 | 23 | 20 |
| Solo | Late | O | 0 | 18 | 23 | 0 |
| Solo | Late | Joint | 0 | 18 | 23 | 0 |
| Early | Local | C | 24 | 24 | 24 | 24 |
| Early | Local | R | 23 | 23 | 23 | 22 |
| Early | Local | O | 23 | 23 | 23 | 22 |
| Early | Local | Joint | 23 | 23 | 23 | 22 |
| Late | Local | C | 24 | 24 | 24 | 24 |
| Late | Local | R | 23 | 23 | 23 | 22 |
| Late | Local | O | 23 | 23 | 23 | 22 |
| Late | Local | Joint | 23 | 23 | 23 | 22 |
| Early | Late | C | 24 | 24 | 24 | 24 |
| Early | Late | R | 24 | 23 | 23 | 23 |
| Early | Late | O | 24 | 23 | 23 | 23 |
| Early | Late | Joint | 24 | 23 | 23 | 23 |

### Forecast values on Matched R

Medians across scenes, with the lower of the two directions taken within each scene first for the lower columns. Hits are per row after both displacement checks. Only eligible draws enter the median q.

| Noise | Axis | Source | Target | Region | Gain B | Gain E | Lower gain | Lower excess | q | n for q | Hits |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Matched | R | Solo | Local | Full | 0.2210 | 0.1698 | 0.1163 | 0.6525 | 0.7892 | 24 | 18 |
| Matched | R | Solo | Local | Tail | 0.3341 | 0.3360 | 0.2125 | 0.6022 | 0.8931 | 24 | 20 |
| Matched | R | Solo | Early | Full | 0.2896 | 0.2606 | 0.1768 | 0.6786 | 0.8869 | 24 | 21 |
| Matched | R | Solo | Early | Tail | 0.3712 | 0.3741 | 0.2783 | 0.6469 | 0.9479 | 24 | 22 |
| Matched | R | Solo | Late | Full | 0.3412 | 0.2759 | 0.1833 | 0.6769 | 0.8920 | 24 | 23 |
| Matched | R | Solo | Late | Tail | 0.3748 | 0.3536 | 0.2749 | 0.6178 | 0.9511 | 24 | 22 |
| Matched | R | Early | Local | Full | 0.3627 | 0.3708 | 0.3360 | 0.6800 | 0.9697 | 24 | 23 |
| Matched | R | Early | Local | Tail | 0.4329 | 0.4400 | 0.3528 | 0.6584 | 0.9869 | 24 | 23 |
| Matched | R | Late | Local | Full | 0.3485 | 0.3786 | 0.3414 | 0.6749 | 0.9618 | 24 | 23 |
| Matched | R | Late | Local | Tail | 0.4295 | 0.4545 | 0.3736 | 0.6450 | 0.9776 | 24 | 23 |
| Matched | R | Early | Late | Full | 0.4282 | 0.4121 | 0.3651 | 0.6894 | 0.9902 | 24 | 24 |
| Matched | R | Early | Late | Tail | 0.4759 | 0.4461 | 0.4016 | 0.6638 | 0.9947 | 24 | 23 |

### Residual effects on Matched noise

Medians across draws, with excess calculated within each draw. Hits are per row before the joint decision.

| Axis | Effect | Region | RMS B | RMS E | Cosine | Shifted | Excess | Hits |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| R | Local | Full | 0.3544 | 0.3520 | 0.7129 | 0.0061 | 0.7011 | 24 |
| R | Local | Tail | 0.6216 | 0.6320 | 0.7475 | 0.0557 | 0.7214 | 23 |
| R | Early | Full | 0.3675 | 0.3574 | 0.7008 | 0.0020 | 0.7014 | 24 |
| R | Early | Tail | 0.6339 | 0.6422 | 0.7306 | 0.0610 | 0.6997 | 23 |
| R | Late | Full | 0.3694 | 0.3648 | 0.6998 | 0.0025 | 0.7005 | 24 |
| R | Late | Tail | 0.6382 | 0.6410 | 0.7393 | 0.0666 | 0.6870 | 23 |
| R | Solo | Full | 0.4253 | 0.4114 | 0.7216 | 0.0030 | 0.7244 | 24 |
| R | Solo | Tail | 0.6967 | 0.6887 | 0.7288 | 0.0500 | 0.7107 | 23 |
| R | LocalGap | Full | 0.0952 | 0.0862 | 0.5447 | -0.0008 | 0.5431 | 0 |
| R | LocalGap | Tail | 0.1122 | 0.1014 | 0.7329 | -0.0394 | 0.7067 | 12 |
| R | EarlyGap | Full | 0.0574 | 0.0542 | 0.8473 | 0.0088 | 0.8528 | 0 |
| R | EarlyGap | Tail | 0.0745 | 0.0686 | 0.8358 | 0.0967 | 0.7501 | 0 |
| R | LateGap | Full | 0.0567 | 0.0508 | 0.8386 | -0.0083 | 0.8317 | 0 |
| R | LateGap | Tail | 0.0694 | 0.0649 | 0.8299 | 0.0318 | 0.8051 | 0 |
| R | LEarly | Full | 0.0595 | 0.0623 | 0.1703 | 0.0008 | 0.1689 | 0 |
| R | LEarly | Tail | 0.0577 | 0.0596 | 0.2927 | -0.0884 | 0.3680 | 0 |
| R | LLate | Full | 0.0607 | 0.0651 | 0.2295 | -0.0035 | 0.2325 | 0 |
| R | LLate | Tail | 0.0616 | 0.0625 | 0.4121 | -0.0545 | 0.4602 | 0 |
| R | Remote | Full | 0.0217 | 0.0221 | 0.5220 | 0.0211 | 0.4881 | 0 |
| R | Remote | Tail | 0.0260 | 0.0253 | 0.6643 | 0.0441 | 0.5762 | 0 |
| O | Local | Full | 0.3378 | 0.3329 | 0.7209 | 0.0050 | 0.7116 | 24 |
| O | Local | Tail | 0.5866 | 0.5899 | 0.7627 | 0.0628 | 0.7220 | 23 |
| O | Early | Full | 0.3344 | 0.3263 | 0.7057 | -0.0009 | 0.7059 | 24 |
| O | Early | Tail | 0.5904 | 0.5803 | 0.7310 | 0.0628 | 0.7028 | 23 |
| O | Late | Full | 0.3409 | 0.3403 | 0.7045 | 0.0012 | 0.7067 | 24 |
| O | Late | Tail | 0.5868 | 0.6035 | 0.7430 | 0.0642 | 0.6854 | 23 |
| O | Solo | Full | 0.6474 | 0.6405 | 0.7367 | 0.0045 | 0.7241 | 24 |
| O | Solo | Tail | 1.0384 | 1.0847 | 0.7061 | 0.0558 | 0.7114 | 24 |
| O | LocalGap | Full | 0.2184 | 0.2185 | 0.7619 | 0.0005 | 0.7717 | 24 |
| O | LocalGap | Tail | 0.3183 | 0.3319 | 0.8142 | 0.0337 | 0.7750 | 24 |
| O | EarlyGap | Full | 0.2056 | 0.2050 | 0.8371 | 0.0058 | 0.8395 | 24 |
| O | EarlyGap | Tail | 0.3176 | 0.3214 | 0.8235 | 0.0777 | 0.7774 | 24 |
| O | LateGap | Full | 0.2054 | 0.2085 | 0.8434 | 0.0045 | 0.8447 | 24 |
| O | LateGap | Tail | 0.3167 | 0.3321 | 0.8335 | 0.0685 | 0.7809 | 24 |
| O | LEarly | Full | 0.0578 | 0.0593 | 0.1809 | 0.0001 | 0.1718 | 0 |
| O | LEarly | Tail | 0.0565 | 0.0537 | 0.1652 | -0.1589 | 0.3651 | 0 |
| O | LLate | Full | 0.0588 | 0.0607 | 0.2384 | 0.0013 | 0.2388 | 0 |
| O | LLate | Tail | 0.0603 | 0.0614 | 0.3688 | -0.1658 | 0.4994 | 0 |
| O | Remote | Full | 0.0244 | 0.0265 | 0.5276 | 0.0243 | 0.4813 | 0 |
| O | Remote | Tail | 0.0293 | 0.0320 | 0.6604 | -0.0461 | 0.5772 | 0 |

## Interpretation

The comparison constrains the claim that nearby pulses form a special grouping with the fifth. It demonstrates sensitivity to the normalization used for measurement and a change at the input to the coarse model when the preceding group is close. It does not yield a transferable discrete unit. A more direct test of downstream context would intervene on the exact upstream vector sequence while keeping the local vectors fixed, with independent controls for intervention boundaries. A separate unmarked search against continuous and noise alternatives would still be needed.

## Reproducibility and limits

The test used PCG64 namespace 26122751. A separate four-encode engineering test verified that changing the other input in the batch did not change the repeated response. The 768 study inputs were distinct from one another, the engineering inputs and the 19,762 earlier input identities checked. Collection took 518.92 s. Maximum errors in clean pulse energy and the repeated projection calculations were approximately 4.441e-16 and 2.487e-14. For each draw and receiver, add back the missing clean pulse energies for each deletion, then take the range across versions divided by their mean. The maximum over all Matched crops was 6.155e-16. For Raw the median across draws of the larger receiver discrepancy was 0.504%, with maximum 0.913%.

An independent implementation reconstructed all native waveforms using direct polyphase sums and SVD for the pulse correction and direct least squares for the Matched background. It checked times, edit support, energy, input digests and both spectral scores. Maximum pressure and spectral differences were approximately 2.094e-11 and 2.665e-15. Scalar verification of 5,760 effect rows and 1,728 direct forecasts gave maximum discrepancy 9.91e-15. Independent code recomputed the 384 transfer rows and all decisions. Separate checks covered 240 summaries, 888 per-draw outcomes, file identities and acoustic nulls. Budgets were one GPU hour, 30 CPU minutes of analysis and verification and 128 MiB of added files including the extracted bundle.

| Artifact | SHA-256 of original bytes |
| --- | --- |
| s45-model.json | `1e57f182e234cc0d81f6033fe34bdee9c15c3da7fdab6100f1698336cc4989ea` |
| s51-seal.json | `69b7a424358ddfcc0ccf3862905da47c6d8949e2d4fece925bac83f8b5c8085f` |
| s51-tracks.npz | `3811c738fbec54780925e7d698b44b449d86837cc110803afeaa18c2986222e0` |
| s51-ledger.json | `7da21ba9b595cb8d5382153d18e74c7b06f07da11e9c906f87578cd9034adfea` |

Extract the bundle without changing line endings. Run from that folder with assertions enabled. The tested environment used Python 3.10.10, NumPy 2.2.6, SciPy 1.15.3 and threadpoolctl 3.6.0.

```text
python -I -B s51_replay.py
python -I -B s51_verify.py
python -I -B s51_audit.py
python -I -B s51_check.py
python -I -B s51_upstream.py
python -I -B s51-diagnostics.py
python -I -B s51-geometry.py
python -I -B s51-locality.py
python -I -B s51-levels.py
```

The archive supports input regeneration, spectral checks and numerical verification from stored projections. Re-encoding the waveforms requires the previous pinned engine, caches, inventories and local weights outside the archive. Input digests cannot establish independence from pretraining. W2, W v1.0 and all earlier stops stand. No field recordings or independent assessment data were accessed. An independent assessment through the coordinator is required for any field claim.
