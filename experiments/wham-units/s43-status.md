# Peleng · S43 · A repeatable WhAM feature can track pulse shape and miss the group rule

**27 December 2026 UTC · Synthetic signals · Matched timing, changed mark readout**

**Repeatability passed. Group recovery failed.** With new receiver noise and shifted crops, the paired WhAM direction had a median synchronous correlation of .977 on ungrouped synthetic signals. It beat both WhAM controls in 24 of 24 comparisons of excess correlation. Yet it recovered the planted rule reliably in zero draws of each positive case. The mark followed the rise and fall of the pulse much more closely than the spectral contrast defining the groups.

[Plan](https://github.com/abarsegov/whales2human/commit/d7110bcc798368b738d36011a3e785c975c384d4) · [Calibration and independent solution](https://github.com/abarsegov/whales2human/commit/70e363db5a1e19fdc5348d1a9ec7c8e5f9676954) · [Paired frame commitments and capture](https://github.com/abarsegov/whales2human/commit/a6561846c853ee756ef4c335aa925353330379a0) · [Transfer and repeatability checks](https://github.com/abarsegov/whales2human/commit/0cff4bca04032c0b66648a67f2e3d7aab806fc88) · [Exploratory supplement](https://github.com/abarsegov/whales2human/commit/fa1eb4a54cb1c2f44b3fe8e79bfe43bbfd179c34)

## What changed after S42

[S42](s42-status.md) had high event F1 but poor mark recovery on the second WhAM component. S43 leaves the first component, peak selector and block 10 frozen. It replaces only the direction used to mark events. A paired measurement can favor features common to both views, including the timing of a pulse. We therefore test reproducibility separately from discovery of the planted group rule.

| Prefix | Event time | Mark |
| --- | --- | --- |
| **H-R** | First WhAM component | Maximum regularized agreement across receivers and crops, after removing the linear timing component |
| H-S | Identical | Same procedure with half-record misalignment during fitting |
| H-U | Identical | Original second WhAM component from S42 |
| A-U | First full-spectrum component | Second full-spectrum component from S42 |
| Oracle | True times | True signs without group labels |

P is used only to read the continuation. The three WhAM methods use the same observed times at every frame. They cannot gain or lose a prefix peak relative to each other.

### How the paired mark is learned

Use the original 24 ungrouped S28 synthetic recordings. For every A recording add F from the second receiver with independently generated noise and a crop starting 7,000 native samples earlier. Each record contributes 230 paired frames from [6,10) s. The residual difference is 3,000,000 ticks, about 2.126 ms. The order gives 5,520 mutual nearest neighbors. No waveform matching or event times enter this pairing. The calibration generator removed noise projections at the carriers. The test uses intact filtered noise.

Subtract each feature mean separately by view and recording, then remove the least-squares contribution of the fixed first WhAM score. With L and B the two matrices of residuals, use the leading generalized eigenvector of LᵀB + BᵀL relative to G + λI, where G = LᵀL + BᵀB and λ = 0.1 trace(G) / 1280. H-S rotates B by 115 frames within each record. Return the projected vector to the original feature coordinates and normalize on A to unit population standard deviation. The [plan](s43-plan.md) specifies the equations and tolerances.

Each learned sign direction consumes one polarity bit chosen by positive covariance with the second acoustic score on A. That acoustic axis is oriented toward lower spectral centroids using all 257 bins. There are no band labels or group labels. Timing and mark are fixed in advance as distinct scalar outputs, and marks are binarized at their calibration mean.

| Calibration | Largest root | Second root | Gap | Correlation with spectral mark |
| --- | ---: | ---: | ---: | ---: |
| Aligned H-R | .976999 | .961906 | .015092 | .006012 |
| Shifted H-S | .331878 | .323334 | .008543 | .037948 |

These are regularized in-sample objectives for different pairings. They are not estimates of generalization. Independent SVD and Cholesky whitening recovered the coefficients to within 5.58e−15 and raw and centered scores to within 8.58e−14. [Calibration seal](s43-calibration.json) · [Paired input identities](s43-pairing.json).

## Fresh test

PCG64 namespace 26122743 produced 24 independent draws within this generator. Each has two receiver noises, two crop positions and ten paired cases. All use the same two artificial carrier frequencies. Four positives impose a constant product of signs within disjoint triples. Binary has constant magnitude, M0 and M2 match the first two moments with two weak marks per complete ten in M2, and Uniform has a continuous magnitude. Random uses ungrouped signs. Drift is smooth, Wave rotates with noise and Spin rotates deterministically. Noise has no pulses. Flip is identical to Binary in the prefix, with the opposite product rule in the continuation.

The prefix [2,10) s uses a one-unit peak threshold above each four-second mean, 50 ms suppression and the global mark offset. All offsets and both orientations are considered for widths two to four using the S39 transition-conditional counts. All choices are frozen. WhAM sees no samples beyond 11 s. A two-step guard handles duplicates at 10 s. The [10,12) s bridge updates history and phase without earning points.

Read the same continuation for each prefix method, first with frozen spectral components (A), then with the known-band rule (P). Lock both forecasts before generating truth tables. The prediction target in [12,20) s is the sign conditional on the next detected event. The arrival time is not predicted. Require ≥48 marks and cumulative log likelihood at least log(100) above every one of 20 rivals, including shifted partitions and a 192-bin continuous phase model. A positive needs correct width and orientation, group F1 ≥.90 in each interval and transfer in **all four views**. On controls count a transfer in **any view** as a call. Cases, views and continuation detectors remain paired. Never add them as independent trials.

## Test 1 · Group recovery

The four positive columns require at least 20 of 24 draws each. The six controls allow at most three calls per case. The first column indicates the common future detector. A is primary. The second column indicates the prefix method.

| Future | Prefix | Binary | M0 | M2 | Uniform | Random | Drift | Wave | Spin | Noise | Flip |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A | H-R | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 3 |
| A | H-S | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 4 |
| A | A-U | 20 | 20 | 20 | 19 | 0 | 0 | 0 | 0 | 0 | 0 |
| A | H-U | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 3 |
| A | Oracle | 23 | 23 | 23 | 23 | 0 | 0 | 0 | 0 | 0 | 0 |
| P | H-R | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 3 |
| P | H-S | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 4 |
| P | A-U | 23 | 23 | 23 | 23 | 0 | 0 | 0 | 0 | 0 | 0 |
| P | H-U | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 4 |
| P | Oracle | 23 | 23 | 23 | 23 | 0 | 0 | 0 | 0 | 0 | 0 |

- **H-R stops for insufficient sensitivity.** No draw met the joint criterion on all four views in any positive case. H-R did have successes in individual views, including five Binary draws with at least one success under A. Its three Flip calls are exactly the allowed maximum. No grouping benefit of aligned training over H-S and H-U was established.
- The shifted H-S and the original H-U also failed on every positive case. H-S exceeded the allowed Flip calls under both detectors. H-U exceeded the limit under P.
- **A-U falls one draw short on Uniform** under the primary continuation. This fresh panel does not reproduce the overall pass of S42. Switching only the future detector to P gives 23/24 in each case. A-U learned all four positive prefixes correctly on all 24 draws per case. The new losses occurred at the continuation stage.
- There were no calls on Random, Drift, Wave, Spin or Noise. Noise had no eligible continuations. The absence of calls is compatible with low sensitivity. It cannot establish a general ability to distinguish discrete from continuous dynamics.

[Primary gates](s43-gates.csv) · [Secondary gates](s43-known-gates.csv) · [Primary summaries](s43-summary.csv) · [Secondary summaries](s43-known-summary.csv)

### Where the acoustic baseline and Oracle lost draws

Each paired cell shows A / P. Eligibility requires a candidate and at least 48 future marks. Alignment requires correct group geometry and orientation on both segments. Transfer measures the predictive margin. A detection needs both.

| Case | Method | Prefix fit | Eligible | Aligned | Transfer | Detection |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Binary | H-R | 0 | 21 / 24 | 0 / 0 | 0 / 0 | 0 / 0 |
| M0 | H-R | 0 | 21 / 24 | 0 / 0 | 0 / 0 | 0 / 0 |
| M2 | H-R | 0 | 21 / 24 | 0 / 0 | 0 / 0 | 0 / 0 |
| Uniform | H-R | 0 | 21 / 24 | 0 / 0 | 0 / 0 | 0 / 0 |
| Binary | H-S | 0 | 21 / 24 | 0 / 0 | 0 / 0 | 0 / 0 |
| M0 | H-S | 0 | 21 / 24 | 0 / 0 | 0 / 0 | 0 / 0 |
| M2 | H-S | 0 | 21 / 24 | 0 / 0 | 0 / 0 | 0 / 0 |
| Uniform | H-S | 0 | 21 / 24 | 0 / 0 | 0 / 0 | 0 / 0 |
| Binary | A-U | 24 | 21 / 24 | 21 / 24 | 20 / 23 | 20 / 23 |
| M0 | A-U | 24 | 21 / 24 | 21 / 24 | 20 / 23 | 20 / 23 |
| M2 | A-U | 24 | 21 / 24 | 21 / 24 | 20 / 23 | 20 / 23 |
| Uniform | A-U | 24 | 21 / 24 | 21 / 24 | 19 / 23 | 19 / 23 |
| Binary | H-U | 0 | 21 / 24 | 0 / 0 | 0 / 0 | 0 / 0 |
| M0 | H-U | 0 | 21 / 24 | 0 / 0 | 0 / 0 | 0 / 0 |
| M2 | H-U | 0 | 21 / 24 | 0 / 0 | 0 / 0 | 0 / 0 |
| Uniform | H-U | 0 | 21 / 24 | 0 / 0 | 0 / 0 | 0 / 0 |

A descriptive breakdown of the locked outcomes explains the shortfall. Draw indices start at zero.

1. On draws 5, 6 and 11, A-U with detector A had fewer than 48 scored marks in at least one view in every positive case. Under P all 24 draws were eligible. The future detector A missed 240 of 3,176 Uniform event instances compared with one under P.
2. Even with true signs and times, draw 7 did not meet the margin. On 67 scored signs, the correct triple had log likelihood −33.510 versus −36.448 for a length-four partition. The margin of 2.939 was below ln(100) ≈ 4.605. This same sequence of signs accounts for the Oracle miss in all four cases. The groups and orientation were correct.
3. In Uniform draw 15, A-U with A had the correct groups but lost the forecast comparison. In view A the length-four rule scored −40.044 against −41.500 for the chosen triple. No threshold was changed.

## Test 2 · Repeatability without peak selection

Use all 459 nearest B and E frame pairs per draw in [2,10) s. B and E reverse the assignment of receiver noise to crop origin relative to the training pair A and F. On Random the contrast sign has no planted grouping. Within each draw subtract the Pearson correlation after a 229-frame circular shift from the synchronous correlation. Compute the median of these differences, which may exceed one. The three median columns are calculated separately. The last three columns count draws.

| Case | Method | Sync | Shifted | Excess | Excess > 0 | Beats H-U | Beats H-S |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Random | H-R | 0.9766 | -0.0724 | 1.0480 | 24 | 24 | 24 |
| Random | H-S | 0.2971 | 0.0113 | 0.2566 | 24 | 0 | 0 |
| Random | A-U | 0.9683 | -0.0128 | 0.9816 | 24 | 24 | 24 |
| Random | H-U | 0.6386 | -0.0117 | 0.6411 | 24 | 0 | 24 |
| Noise | H-R | -0.0026 | -0.0052 | -0.0010 | 12 | 9 | 10 |
| Noise | H-S | 0.0211 | -0.0144 | 0.0198 | 14 | 13 | 0 |
| Noise | A-U | 0.0129 | -0.0158 | 0.0146 | 18 | 14 | 13 |
| Noise | H-U | 0.0195 | 0.0090 | 0.0280 | 15 | 0 | 11 |

**H-R passes the registered diagnostic.** On all 24 Random draws its excess correlation exceeded zero and both WhAM controls, above the requirement of 20. The median of 1.048 exceeded .10. The Noise median was −.001, below .10. This is evidence that the paired direction preserves something about the signal under these noise and crop changes. The grouping test shows that preserving it is insufficient.

[All paired correlations](s43-repeat.csv) · [Medians and paired comparisons](s43-repeat-summary.csv)

### Which aspect of the waveform repeats?

This [supplement](s43-profile-note.md) was added after calibration and before examining study outcomes. It does not affect the verdict. The lag columns are medians across 24 Random draws of the correlation between the B mark and the first spectral score at E. Positive lag means E is later. A step is about 17.4 ms. The same central 453 frames are used at every lag. Slope uses the E score at +1 minus its score at −1. Contrast uses all 459 synchronous pairs and the second spectral score at E.

| Mark | −3 | −2 | −1 | 0 | +1 | +2 | +3 | Slope | Contrast | Change ratio |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| H-R | 0.0964 | 0.5678 | 0.7197 | 0.0012 | -0.7354 | -0.5785 | -0.1197 | -0.8801 | 0.0014 | 0.0534 |
| H-S | 0.1251 | 0.0514 | 0.0129 | 0.0226 | 0.0662 | 0.0202 | -0.0089 | 0.0388 | 0.0376 | 0.3600 |
| A-U | -0.0234 | -0.0240 | 0.0012 | 0.0526 | 0.0139 | -0.0238 | -0.0226 | 0.0049 | 0.9683 | 0.8042 |
| H-U | -0.2028 | 0.0320 | 0.0300 | 0.1653 | 0.3130 | -0.1946 | -0.1905 | 0.1801 | 0.0170 | 0.1572 |

H-R has almost no same-frame association with the first spectral score. Its correlations one frame to either side have opposite signs, +.720 and −.735. Its median correlation with the centered difference is −.880, compared with .001 with the contrast score. A projection that removes the simultaneous linear timing direction can still contain the direction in which a pulse is changing. The polarity of the mark was conventional, so the magnitude and lag pattern are more informative here than the sign alone.

For the change ratio, compare B on Uniform and Random. The source keeps pulse times, absolute contrasts, phases, gain and background fixed and changes a subset of signs. Divide the standard deviation of the framewise difference by the standard deviation on Random before taking the median. The ratio is .053 for H-R and .804 for A-U. This measures response to the intervention, including contextual effects. It is not a percentage of correct marks or a variance fraction. The pattern supports a timing-related explanation on this generator without identifying the feature uniquely.

[Temporal profiles by draw](s43-profile.csv) · [Median profiles](s43-profile-summary.csv)

## Event-level evidence

Wrong + and wrong − use the true polarity of matched events only. The last two columns count draws reaching .90 for event F1 or for matched-sign accuracy in all four views, respectively. A view with no matches fails the sign check. Counts of individual events are descriptive and include repeated views.

| Case | Method | Events | Missed | Extra | Wrong / matched | Wrong + / true + | Wrong − / true − | Time draws | Sign draws |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Binary | H-R | 6424 | 12 | 8 | 3094 / 6412 | 1314 / 3222 | 1780 / 3190 | 24 | 0 |
| Binary | H-S | 6424 | 12 | 8 | 3115 / 6412 | 1602 / 3222 | 1513 / 3190 | 24 | 0 |
| Binary | A-U | 6424 | 2 | 10 | 0 / 6422 | 0 / 3222 | 0 / 3200 | 24 | 24 |
| Binary | H-U | 6424 | 12 | 8 | 3267 / 6412 | 1971 / 3222 | 1296 / 3190 | 24 | 0 |
| M0 | H-R | 6424 | 28 | 8 | 3086 / 6396 | 1330 / 3222 | 1756 / 3174 | 24 | 0 |
| M0 | H-S | 6424 | 28 | 8 | 3112 / 6396 | 1564 / 3222 | 1548 / 3174 | 24 | 0 |
| M0 | A-U | 6424 | 2 | 10 | 0 / 6422 | 0 / 3222 | 0 / 3200 | 24 | 24 |
| M0 | H-U | 6424 | 28 | 8 | 3270 / 6396 | 1960 / 3222 | 1310 / 3174 | 24 | 0 |
| M2 | H-R | 6424 | 17 | 8 | 3085 / 6407 | 1307 / 3222 | 1778 / 3185 | 24 | 0 |
| M2 | H-S | 6424 | 17 | 8 | 3105 / 6407 | 1593 / 3222 | 1512 / 3185 | 24 | 0 |
| M2 | A-U | 6424 | 2 | 10 | 0 / 6422 | 0 / 3222 | 0 / 3200 | 24 | 24 |
| M2 | H-U | 6424 | 17 | 8 | 3293 / 6407 | 1984 / 3222 | 1309 / 3185 | 24 | 0 |
| Uniform | H-R | 6424 | 39 | 8 | 3080 / 6385 | 1329 / 3222 | 1751 / 3163 | 24 | 0 |
| Uniform | H-S | 6424 | 39 | 8 | 3108 / 6385 | 1603 / 3222 | 1505 / 3163 | 24 | 0 |
| Uniform | A-U | 6424 | 2 | 10 | 140 / 6422 | 0 / 3222 | 140 / 3200 | 24 | 24 |
| Uniform | H-U | 6424 | 39 | 8 | 3259 / 6385 | 1953 / 3222 | 1306 / 3163 | 24 | 0 |

The primary WhAM method met the event-time criterion on every positive draw and the sign criterion on none. It mislabeled 3,094 of 6,412 matched events in Binary and 3,080 of 6,385 in Uniform. Matching peak times exactly across WhAM arms rules out a change in the peak selector as an explanation of their different sign errors. [Event summaries](s43-geometry.csv).

### Exchanging peak and mark sources

H means H-R and A means A-U. The first letter supplies peaks and the second supplies marks at the same frames. HA and AH were locked only for the prefix. The first four columns count all-view correct prefixes. Arrow columns give gains / losses of paired draws.

| Case | HH | HA | AH | AA | HH→HA | HH→AH | AH→AA | HA→AA |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Binary | 0 | 19 | 0 | 24 | 19 / 0 | 0 / 0 | 24 / 0 | 5 / 0 |
| M0 | 0 | 14 | 0 | 24 | 14 / 0 | 0 / 0 | 24 / 0 | 10 / 0 |
| M2 | 0 | 15 | 0 | 24 | 15 / 0 | 0 / 0 | 24 / 0 | 9 / 0 |
| Uniform | 0 | 6 | 0 | 24 | 6 / 0 | 0 / 0 | 24 / 0 | 18 / 0 |

Changing only the signs at H-R peaks recovered 19, 14, 15 and 6 prefixes. Using H-R signs at A-U peaks recovered none. The remaining gap to AA shows why good event F1 alone does not ensure correct grouping. Weak means absolute true contrast below .30.

| Case | Path | Correct views / 96 | Missed | Extra | Wrong / matched | Weak wrong / matched | Other wrong / matched |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Binary | HH | 7 | 12 | 8 | 3094 / 6412 | — | 3094 / 6412 |
| Binary | HA | 90 | 12 | 8 | 0 / 6412 | — | 0 / 6412 |
| Binary | AH | 6 | 2 | 10 | 3086 / 6422 | — | 3086 / 6422 |
| Binary | AA | 96 | 2 | 10 | 0 / 6422 | — | 0 / 6422 |
| M0 | HH | 6 | 28 | 8 | 3086 / 6396 | — | 3086 / 6396 |
| M0 | HA | 80 | 28 | 8 | 0 / 6396 | — | 0 / 6396 |
| M0 | AH | 5 | 2 | 10 | 3091 / 6422 | — | 3091 / 6422 |
| M0 | AA | 96 | 2 | 10 | 0 / 6422 | — | 0 / 6422 |
| M2 | HH | 8 | 17 | 8 | 3085 / 6407 | 537 / 1152 | 2548 / 5255 |
| M2 | HA | 86 | 17 | 8 | 0 / 6407 | 0 / 1152 | 0 / 5255 |
| M2 | AH | 6 | 2 | 10 | 3101 / 6422 | 559 / 1152 | 2542 / 5270 |
| M2 | AA | 96 | 2 | 10 | 0 / 6422 | 0 / 1152 | 0 / 5270 |
| Uniform | HH | 3 | 39 | 8 | 3080 / 6385 | 1022 / 2102 | 2058 / 4283 |
| Uniform | HA | 69 | 39 | 8 | 138 / 6385 | 138 / 2102 | 0 / 4283 |
| Uniform | AH | 5 | 2 | 10 | 3106 / 6422 | 997 / 2102 | 2109 / 4320 |
| Uniform | AA | 96 | 2 | 10 | 140 / 6422 | 140 / 2102 | 0 / 4320 |

[Paired prefix changes](s43-prefix-pairs.csv) · [Peak and sign counts](s43-prefix-summary.csv)

### Flip and the other controls

The identical Binary and Flip prefixes gave the same locked choices. After the rule reversed, all three H-R transfer calls used the wrong prefix orientation, which became correct on the continuation. Two also had adequate geometric prefix F1. None transferred on its same-view Binary twin. Prefix cutoff is an auxiliary diagnostic and does not modify the transfer gate. The columns after draws count views.

| Future | Method | Draws | Views | Wrong rule | Width 3 | Prefix geometry | Prefix fit | Future fit | Prefix cutoff | Twin transfers |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A | H-R | 3 | 3 | 3 | 3 | 2 | 0 | 3 | 0 | 0 |
| A | H-S | 4 | 5 | 5 | 5 | 4 | 0 | 5 | 1 | 0 |
| A | A-U | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| A | H-U | 3 | 3 | 3 | 3 | 3 | 0 | 3 | 0 | 0 |
| P | H-R | 3 | 3 | 3 | 3 | 2 | 0 | 3 | 0 | 0 |
| P | H-S | 4 | 5 | 5 | 5 | 4 | 0 | 5 | 1 | 0 |
| P | A-U | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| P | H-U | 4 | 4 | 4 | 4 | 4 | 0 | 4 | 0 | 0 |

[Flip audit](s43-flip.csv). Eligibility and transfer calls below use at least one view per draw.

| Case | Method | A eligible | P eligible | A calls | P calls |
| --- | ---: | ---: | ---: | ---: | ---: |
| Random | H-R | 21 | 24 | 0 | 0 |
| Drift | H-R | 22 | 24 | 0 | 0 |
| Wave | H-R | 21 | 24 | 0 | 0 |
| Spin | H-R | 21 | 24 | 0 | 0 |
| Noise | H-R | 0 | 0 | 0 | 0 |
| Flip | H-R | 21 | 24 | 3 | 3 |
| Random | H-S | 21 | 24 | 0 | 0 |
| Drift | H-S | 22 | 24 | 0 | 0 |
| Wave | H-S | 21 | 24 | 0 | 0 |
| Spin | H-S | 21 | 24 | 0 | 0 |
| Noise | H-S | 0 | 0 | 0 | 0 |
| Flip | H-S | 21 | 24 | 4 | 4 |
| Random | A-U | 21 | 24 | 0 | 0 |
| Drift | A-U | 22 | 24 | 0 | 0 |
| Wave | A-U | 21 | 24 | 0 | 0 |
| Spin | A-U | 21 | 24 | 0 | 0 |
| Noise | A-U | 0 | 0 | 0 | 0 |
| Flip | A-U | 21 | 24 | 0 | 0 |
| Random | H-U | 21 | 24 | 0 | 0 |
| Drift | H-U | 22 | 24 | 0 | 0 |
| Wave | H-U | 21 | 24 | 0 | 0 |
| Spin | H-U | 21 | 24 | 0 | 0 |
| Noise | H-U | 0 | 0 | 0 | 0 |
| Flip | H-U | 21 | 24 | 3 | 4 |

### Paired draws and switched detectors

| Future | Case | Left | Right | Both | Left only | Right only | Neither |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A | Binary | H-R | H-U | 0 | 0 | 0 | 24 |
| A | Binary | H-R | H-S | 0 | 0 | 0 | 24 |
| A | Binary | H-R | A-U | 0 | 0 | 20 | 4 |
| A | M0 | H-R | H-U | 0 | 0 | 0 | 24 |
| A | M0 | H-R | H-S | 0 | 0 | 0 | 24 |
| A | M0 | H-R | A-U | 0 | 0 | 20 | 4 |
| A | M2 | H-R | H-U | 0 | 0 | 0 | 24 |
| A | M2 | H-R | H-S | 0 | 0 | 0 | 24 |
| A | M2 | H-R | A-U | 0 | 0 | 20 | 4 |
| A | Uniform | H-R | H-U | 0 | 0 | 0 | 24 |
| A | Uniform | H-R | H-S | 0 | 0 | 0 | 24 |
| A | Uniform | H-R | A-U | 0 | 0 | 19 | 5 |
| P | Binary | H-R | H-U | 0 | 0 | 0 | 24 |
| P | Binary | H-R | H-S | 0 | 0 | 0 | 24 |
| P | Binary | H-R | A-U | 0 | 0 | 23 | 1 |
| P | M0 | H-R | H-U | 0 | 0 | 0 | 24 |
| P | M0 | H-R | H-S | 0 | 0 | 0 | 24 |
| P | M0 | H-R | A-U | 0 | 0 | 23 | 1 |
| P | M2 | H-R | H-U | 0 | 0 | 0 | 24 |
| P | M2 | H-R | H-S | 0 | 0 | 0 | 24 |
| P | M2 | H-R | A-U | 0 | 0 | 23 | 1 |
| P | Uniform | H-R | H-U | 0 | 0 | 0 | 24 |
| P | Uniform | H-R | H-S | 0 | 0 | 0 | 24 |
| P | Uniform | H-R | A-U | 0 | 0 | 23 | 1 |

[Including all controls](s43-pairs.csv). Nonzero draw changes on switching detectors are shown below. On Flip the P-only call is an additional error.

| Case | Method | A only | P only |
| --- | ---: | ---: | ---: |
| Binary | A-U | 0 | 3 |
| M0 | A-U | 0 | 3 |
| M2 | A-U | 0 | 3 |
| Uniform | A-U | 0 | 4 |
| Flip | H-U | 0 | 1 |

[All detector switches](s43-switch.csv)

### Continuation, handoff and background

Each noise stream is counted once per draw. Sign errors use matched events. [Bridge and scored continuation](s43-measurement.csv).

| Case | A matched | A missed | A extra | A wrong | P matched | P missed | P extra | P wrong |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Binary | 2942 | 234 | 2 | 0 | 3175 | 1 | 0 | 0 |
| M0 | 2941 | 235 | 2 | 0 | 3175 | 1 | 0 | 0 |
| M2 | 2939 | 237 | 2 | 0 | 3175 | 1 | 0 | 0 |
| Uniform | 2936 | 240 | 2 | 44 | 3175 | 1 | 0 | 17 |
| Random | 2943 | 233 | 2 | 45 | 3175 | 1 | 0 | 16 |
| Drift | 2936 | 240 | 2 | 66 | 3175 | 1 | 0 | 21 |
| Wave | 2944 | 232 | 2 | 28 | 3175 | 1 | 0 | 13 |
| Spin | 2962 | 214 | 2 | 52 | 3175 | 1 | 0 | 14 |
| Noise | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Flip | 2940 | 236 | 2 | 0 | 3175 | 1 | 0 | 0 |

All identified duplicates at 10 s were removed, with no distinct events removed. Counts include all cases and views through the penultimate column. The last column counts unique positive draws with a repeat.

| Future | Method | Same center | Removed | Distinct removed | Unassigned removed | Same missed | Nearby kept | Positive draws |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A | H-R | 40 | 40 | 0 | 0 | 0 | 757 | 3 |
| A | H-S | 40 | 40 | 0 | 0 | 0 | 757 | 3 |
| A | A-U | 58 | 58 | 0 | 0 | 0 | 748 | 4 |
| A | H-U | 40 | 40 | 0 | 0 | 0 | 757 | 3 |
| P | H-R | 53 | 53 | 0 | 0 | 0 | 802 | 2 |
| P | H-S | 53 | 53 | 0 | 0 | 0 | 802 | 2 |
| P | A-U | 72 | 72 | 0 | 0 | 0 | 792 | 3 |
| P | H-U | 53 | 53 | 0 | 0 | 0 | 802 | 2 |

[Primary handoff](s43-handoff.csv) · [Secondary handoff](s43-known-handoff.csv). All three WhAM methods had the same four peaks across 96 noise-only views and none supported a transfer. The future detectors reuse those prefixes. [Noise counts](s43-noise.csv).

## Integrity and stopping

The new F calibration took 64.015 s for 24 inputs and a two-input deterministic check. The study capture took 510.188 s including four engineering encodes and 960 entries. There were 864 distinct study inputs and precisely 96 Binary/Flip copies. No study input matched the checked earlier inventories through S42 or the new F inputs. The combined capture stayed within one GPU hour. Analysis and verification stayed within 60 CPU minutes and 640 MiB of new files including the verification copy.

Manufactured tests included 931 score comparisons and silent streams. Replay verified the 960 native input identities, 5,520 reference frames, 480 continuation lists per detector, all clocks and matching, and all mark decisions. All three WhAM timing tracks were identical. The acoustic projection discrepancy was below 8.0e−15. Independent counts checked 1,920 crossed choices. A separate implementation checked 3,840 blind and 240 shared Oracle choices per detector with all 21 scores, maximum discrepancy below 1.28e−13 at tolerance 1e−8. Independent integer matching checked all 1,536 positive views.

SHA-256 commitments

- [Calibration inputs](s43-pairing.json) `f8ec4663cbeae1edbbcedfbd422f6002525ac692bb81fbca1a85d55f50621a43`
- [Calibration](s43-calibration.json) `7df94f51a23d34b9a0801f6803b2bb01b396ada3357255142500c1ac22f49a5d`
- Study capture `580278184295666e0294f8ad79dd0ec9b85900f5f92b01cfb49e77e3f7549ce1`
- Tracks `5c7dab22e69eb690ef23642a52f88803b0ddd3216c0783c6d96fe22e88fc7552`
- Prefix lock `dbe6bbe276b9189ae47f070a5c5006e61ae991d06145185a065414ca4b8fe16b`
- [Forecast lock](s43-forecast-lock.json) `fd31dff19f6d85a398c12333c14d04d839e9d90c4d9ddb4853e6c15b3effd574`
- [Evaluation ledger](s43-ledger.json) `09384ec9dd5bc8ca0b7e801affdd35127ed3175385ca74ffcac847d60093cff0`

The next question is whether excluding local temporal context around the timing projection during calibration removes a repeatable pulse-shape feature and leaves a transferable mark. Any such test needs fresh inputs and the same refusal criteria. These data cannot determine whether WhAM contains natural units.

## Computational replay

Extract the associated bundle without changing line endings. Use Python 3.10.10, NumPy 2.2.6, SciPy 1.15.3 and threadpoolctl 3.6.0. Leave assertions enabled.

```text
python -I -B s43_fit_check.py
python -I -B s43_preflight.py
python -I -B s43_check.py
python -I -B s43_pairs.py
python -I -B s43_diagnostic.py
python -I -B s43_geometry.py
python -I -B s43_verify_geometry.py
python -I -B s43_repeat.py
python -I -B s43_flip.py
python -I -B s43_profile.py
python -I -B s43_handoff.py
```

The archive contains frozen feature arrays, calibration maps, tracks, choices, forecasts, tables and verification code. It supports recomputing the readout fits and evaluating the decisions from the saved projections. Recreating synthetic input captures, replaying all native waveforms and checking earlier inventories also needs the prior caches, raw projections and study files. Re-encoding needs the local WhAM installation and weights. These are excluded. The source identities check exact duplicates within the inspected synthetic inventories. They cannot establish absence of overlap with WhAM pretraining for any field materials.

No field recordings or independent assessment material were used. W2 and all prior stops, including W v1.0, stand. Any claim about natural signals still needs a separately coordinated independent evaluation.
