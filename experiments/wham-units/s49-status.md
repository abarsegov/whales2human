# Peleng · S49 · An isolated displacement predicts the original WhAM response more readily than the residual

**27 December 2026 UTC · Frozen WhAM · Synthetic intervention · Primary forecast failed**

The change in the frozen projection C after shifting one isolated pulse per series predicted the change in a complete series on the opposite receiver in **22/24 scenes**. After subtracting the frozen linear acoustic prediction the corresponding count was **0/24**. The joint primary decision failed. The residual displacement itself was reproducible in all four contexts on 22 scenes. These results distinguish detecting an effect from predicting its magnitude in another context. They do not demonstrate a discrete unit.

[Plan before generation](https://github.com/abarsegov/whales2human/blob/3f2ef5bb4c58f6618b641ff551648d363935aa43/experiments/wham-units/s49-plan.md) · [Implementation frozen before encoding](https://github.com/abarsegov/whales2human/commit/f226e50b568cd453d6420f4192acaa573f7faa24) · [Decisions](s49-gates.json) · [By scene](s49-draws.csv) · [Forecast summary](s49-forecast-summary.csv) · [All axes](s49-summary.csv) · [Ledger](s49-ledger.json)

## Four paired contexts

[S48](s48-status.md) established persistence of a response when the sixth pulse was moved or deleted. Four preceding pulses still remained. S49 removes both sets of neighbors factorially. A scene consists of five pulse series with centers about 1.5 s apart. Change the position of the fifth pulse by 40–80 ms in each series, with independently randomized initial direction. Perform **the same movement with the same waveforms** under four conditions.

| State | Earlier four present | Sixth present | Pulses in recording |
| --- | --- | --- | ---: |
| Train | Yes | Yes | 30 |
| Prefix | Yes | No | 25 |
| Pair | No | Yes | 10 |
| Solo | No | No | 5 |

Solo still contains five widely separated pulses in a recording. Removing neighbors also changes pulse density and total energy. As in S48, B and E are noisy synthetic receivers with independent backgrounds and recording origins 7,000 samples apart. For Matched, project out three noise components along the displacement, the first four pulses and the sixth pulse across the five series. This equalizes the energy of the two displacement versions in each context and preserves the known energy difference due to the deleted pulses. Raw retains the original background. The same background is used across a receiver's eight versions. Only scenes count as replicates.

## Readouts and test regions

Freeze the S44 maps and the S45 model. Use C, a fixed block-10 WhAM projection, A, the leading component of the acoustic power spectrum, and H, the first WhAM component. Pool means and population scales over eight versions and 459 frames per receiver, scene and noise condition. A 25-frame linear predictor L from A estimates C. The residual R is C minus L. O computes the residual with separate normalization for each recording. Reference times never enter the encoder or the acoustic prediction.

Use 435 central frames for Full. Tail concatenates 15 frames starting near each original sixth pulse time, even when it is absent. Tail covers approximately 244 ms from each reference, 75 samples total. Its local spectral windows do not touch either position of the fifth pulse. However, the window of L can include the changed acoustics. These measurements require paired interventions. The time of the reference is given for Tail only.

On each axis let D be the edited curve minus the unedited curve. A hit requires root mean square (RMS) ≥.10 on both receivers and a cosine advantage ≥.30 for matched receivers over rotating E by +217 frames on Full or +30 on Tail. Both cosines are set to zero when either RMS is below 1e−10. For each target X compute XGap as (D_X − D_Solo)/2 and Factor as (D_Train − D_Prefix − D_Pair + D_Solo)/4. In a common-scale additive response these contrasts vanish. Factor measures whether the earlier and later neighbors jointly alter the displacement effect beyond their separate contributions.

## Cross-receiver forecasts

Use the Solo displacement on the **other receiver** to predict the displacement in Train, Prefix or Pair. No gain, shift, lag or other parameter is learned. The gain for target x and prediction y is

`1 − sum((x − y)^2) / max(sum(x^2), 1e−12)`.

Zero gain ties a prediction of no change. For a successful forecast require both directions to have positive gain and a cosine advantage ≥.30 over the same positive rotations of the predictor. Cosine is zero when either norm <1e−10. Both Solo and the target must also hit in the direct reproducibility test.

To summarize agreement across receivers, let shared be the mean product of the target displacements on B and E. Compute q as one minus the mean product of the two **within-receiver** prediction errors divided by shared, only for shared ≥.01. This is a descriptive ratio. It can be negative or exceed one. It does not substitute for the direct forecasts.

Throughout, require both noise conditions on the same draws. Both means Full and Tail on each of the same draws. The decision threshold is **20 of 24 draws**. State, Gap and Factor require R and O together. Persistence requires all four states. C, R and O forecasts are also reported separately. Primary requires C and R together on Train. Generalization requires both axes across all three targets, and Robust adds O across all targets. No decisions use the diagnostic ratios or any pooling across independent draws.

## Acoustic controls

The acoustic A displacement hit on Full in all states under both noise conditions in all 24 draws. Its Tail effect and all A and L gaps and factorial interactions were below 1e−10 RMS. On the common scale the linear acoustic displacement is the same across contexts within each receiver.

To check the S45 regression, predict C on E using A on B under ordinary single-record normalization. Average the two displacement versions per draw. The columns show median aligned Pearson correlation, median rotated correlation and median paired difference. Each row had to reach .50 aligned, at most .10 absolute rotated, and ≥20 draws with paired advantage ≥.40. All passed. [Transfer data](s49-transfer.csv)

| Noise | State | Aligned | Rotated | Gap | Wins | Decision |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Matched | Train | 0.8518 | -0.0037 | 0.8448 | 24 | Pass |
| Matched | Prefix | 0.8535 | -0.0082 | 0.8607 | 24 | Pass |
| Matched | Pair | 0.8069 | -0.0085 | 0.8159 | 24 | Pass |
| Matched | Solo | 0.7677 | 0.0011 | 0.7713 | 24 | Pass |
| Raw | Train | 0.8513 | -0.0034 | 0.8447 | 24 | Pass |
| Raw | Prefix | 0.8535 | -0.0075 | 0.8605 | 24 | Pass |
| Raw | Pair | 0.8063 | -0.0077 | 0.8164 | 24 | Pass |
| Raw | Solo | 0.7675 | -0.0007 | 0.7693 | 24 | Pass |

## Registered decisions

| Effect | Full | Tail | Both | Decision |
| --- | ---: | ---: | ---: | ---: |
| Train | 24 | 22 | 22 | Pass |
| Prefix | 24 | 23 | 23 | Pass |
| Pair | 24 | 22 | 22 | Pass |
| Solo | 24 | 22 | 22 | Pass |
| TrainGap | 24 | 22 | 22 | Pass |
| PrefixGap | 24 | 22 | 22 | Pass |
| PairGap | 16 | 19 | 12 | Fail |
| Factor | 0 | 0 | 0 | Fail |
| Persistence | 24 | 22 | 22 | Pass |
| C_Train | 24 | 22 | 22 | Pass |
| C_Prefix | 24 | 22 | 22 | Pass |
| C_Pair | 24 | 22 | 22 | Pass |
| R_Train | 0 | 0 | 0 | Fail |
| R_Prefix | 3 | 15 | 2 | Fail |
| R_Pair | 23 | 20 | 20 | Pass |
| O_Train | 0 | 0 | 0 | Fail |
| O_Prefix | 0 | 0 | 0 | Fail |
| O_Pair | 10 | 13 | 9 | Fail |
| Primary | 0 | 0 | 0 | Fail |
| Generalization | 0 | 0 | 0 | Fail |
| Robust | 0 | 0 | 0 | Fail |

The primary failure is specific to predicting the residual with the isolated displacement. Both the response in the complete series and the response in isolation met the reproducibility rule in 22 scenes. The Train and Prefix gaps also reproduced in 22. The Pair gap reached 12. Factor never met the joint requirement. That last result does not rule out smaller interactions.

The common-scale R forecast passed on Pair alone at the threshold of 20, with 2 on Prefix and 0 on Train. Using separate normalization reduced Pair to 9. Selection of Pair or of a single normalization cannot rescue the primary decision.

### Direct forecast diagnostics

Each column counts draws meeting the condition for both regions, both noise policies and all relevant axes and targets for that row. Gain and alignment each require both directions. Both displacements counts reproducible Solo and target effects. Joint is their intersection.

| Forecast | Gain | Alignment | Both displacements | Joint |
| --- | ---: | ---: | ---: | ---: |
| Robust | 0 | 22 | 22 | 0 |
| Generalization | 0 | 22 | 22 | 0 |
| Primary | 0 | 22 | 22 | 0 |
| C_Train | 24 | 22 | 22 | 22 |
| C_Prefix | 24 | 22 | 22 | 22 |
| C_Pair | 24 | 22 | 22 | 22 |
| R_Train | 0 | 22 | 22 | 0 |
| R_Prefix | 3 | 22 | 22 | 2 |
| R_Pair | 21 | 22 | 22 | 20 |
| O_Train | 0 | 22 | 22 | 0 |
| O_Prefix | 0 | 22 | 23 | 0 |
| O_Pair | 9 | 22 | 22 | 9 |

For R on Train the two displacement curves still met the required alignment advantage in 22 draws. No draw met the gain criterion across all required conditions. The table below gives per-policy medians across draws. The two lower columns take the lower of the two directions within a draw first. Hits include both displacement checks on that row. See the [complete table](s49-forecast-summary.csv) for other target and axis combinations. The q column uses only eligible draws. No q threshold was used.

| Noise | Axis | Target | Region | Gain B | Gain E | Lower gain | Lower excess | q | n for q | Hits |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Matched | C | Train | Full | 0.7594 | 0.8022 | 0.7536 | 0.9249 | 0.8602 | 24 | 24 |
| Matched | C | Train | Tail | 0.7975 | 0.8397 | 0.7920 | 1.1526 | 0.8900 | 24 | 22 |
| Matched | R | Train | Full | -0.6359 | -0.5635 | -0.8426 | 0.5806 | -0.2885 | 24 | 0 |
| Matched | R | Train | Tail | -0.4081 | -0.3054 | -0.6846 | 0.6506 | -0.0401 | 24 | 1 |
| Matched | R | Prefix | Full | -0.0705 | 0.0010 | -0.1747 | 0.6978 | 0.3831 | 24 | 3 |
| Matched | R | Prefix | Tail | 0.1715 | 0.2866 | 0.0768 | 0.8731 | 0.5961 | 24 | 15 |
| Matched | R | Pair | Full | 0.3877 | 0.4034 | 0.3112 | 0.7657 | 0.8057 | 24 | 23 |
| Matched | R | Pair | Tail | 0.3125 | 0.4038 | 0.2262 | 0.8208 | 0.7271 | 24 | 20 |
| Matched | O | Train | Full | -2.7195 | -2.5392 | -2.9849 | 0.5307 | -2.1132 | 24 | 0 |
| Matched | O | Train | Tail | -1.5367 | -1.0600 | -1.7780 | 0.6802 | -0.5077 | 24 | 0 |
| Raw | C | Train | Full | 0.7589 | 0.8024 | 0.7483 | 0.9262 | 0.8590 | 24 | 24 |
| Raw | C | Train | Tail | 0.8004 | 0.8364 | 0.7964 | 1.1523 | 0.8881 | 24 | 22 |
| Raw | R | Train | Full | -0.5949 | -0.5740 | -0.8958 | 0.5785 | -0.2929 | 24 | 0 |
| Raw | R | Train | Tail | -0.4061 | -0.3354 | -0.6610 | 0.6514 | -0.0495 | 24 | 0 |
| Raw | O | Train | Full | -2.6668 | -2.5419 | -2.9897 | 0.5285 | -2.1129 | 24 | 0 |
| Raw | O | Train | Tail | -1.5703 | -1.0410 | -1.7182 | 0.6810 | -0.5158 | 24 | 0 |

## What changed after subtraction?

This scale breakdown is **descriptive, added after scoring**. It does not alter the decisions. For the primary Train forecast take the RMS of target, prediction and error and the unrotated cosine separately in each direction. Average the two directions within each draw and take medians across the 24 draws. The script s49-scale.py in the local replay archive checks these against the gains and the original projections. These marginal medians cannot be substituted into the paired gain formula.

| Noise | Region | Axis | Target RMS | Prediction RMS | Error RMS | Cosine |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Matched | Full | C | 0.9220 | 1.1441 | 0.4271 | 0.9359 |
| Matched | Full | R | 0.3471 | 0.5598 | 0.4395 | 0.6318 |
| Matched | Tail | C | 1.6364 | 2.1353 | 0.6942 | 0.9702 |
| Matched | Tail | R | 0.5999 | 0.9487 | 0.6937 | 0.6827 |
| Raw | Full | C | 0.9217 | 1.1472 | 0.4289 | 0.9365 |
| Raw | Full | R | 0.3473 | 0.5605 | 0.4381 | 0.6265 |
| Raw | Tail | C | 1.6371 | 2.1189 | 0.6871 | 0.9702 |
| Raw | Tail | R | 0.5995 | 0.9476 | 0.6970 | 0.6842 |

In Matched Full, subtracting L reduced the median target RMS from .922 to .347. The error remained close to .43. The same error scale that was tolerable for C can exceed the entire size of R. The shared-scale subtraction cancels exactly in the **within-receiver** Train versus Solo contrast because the same L displacement is subtracted on both sides. For a forecast across receivers it leaves a difference between the two receivers' L displacements. A forecast failure here does not by itself imply an extra categorical signal in the residual.

### Effect sizes under Matched noise

Entries are medians across draws. Excess is calculated within each draw before taking its median. Row counts refer to the specified axis, noise and region only.

| Axis | Effect | Region | RMS B | RMS E | Cosine | Shifted | Excess | Hits |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| R | Train | Full | 0.3526 | 0.3466 | 0.7537 | 0.0087 | 0.7459 | 24 |
| R | Train | Tail | 0.5967 | 0.6046 | 0.7781 | -0.0803 | 0.7633 | 23 |
| R | Prefix | Full | 0.3806 | 0.3819 | 0.8125 | 0.0146 | 0.7922 | 24 |
| R | Prefix | Tail | 0.6705 | 0.6849 | 0.8212 | -0.1442 | 0.9883 | 23 |
| R | Pair | Full | 0.4406 | 0.4373 | 0.8017 | 0.0078 | 0.7953 | 24 |
| R | Pair | Tail | 0.7257 | 0.7195 | 0.8056 | -0.1108 | 0.8658 | 22 |
| R | Solo | Full | 0.5603 | 0.5602 | 0.8592 | 0.0109 | 0.8406 | 24 |
| R | Solo | Tail | 0.9342 | 0.9503 | 0.8789 | -0.1311 | 1.0157 | 22 |
| R | TrainGap | Full | 0.1933 | 0.1954 | 0.7904 | 0.0070 | 0.7755 | 24 |
| R | TrainGap | Tail | 0.2944 | 0.3030 | 0.8392 | -0.1639 | 0.9637 | 22 |
| R | PrefixGap | Full | 0.1594 | 0.1563 | 0.7447 | 0.0139 | 0.7431 | 24 |
| R | PrefixGap | Tail | 0.2101 | 0.2080 | 0.8349 | -0.1018 | 0.8954 | 22 |
| R | PairGap | Full | 0.1107 | 0.1152 | 0.6317 | 0.0060 | 0.6097 | 17 |
| R | PairGap | Tail | 0.2057 | 0.2162 | 0.6665 | -0.0675 | 0.7416 | 21 |
| R | Factor | Full | 0.0387 | 0.0370 | 0.4838 | 0.0118 | 0.4427 | 0 |
| R | Factor | Tail | 0.0608 | 0.0621 | 0.5548 | -0.0657 | 0.6401 | 0 |
| O | Train | Full | 0.3103 | 0.3045 | 0.7862 | 0.0101 | 0.7729 | 24 |
| O | Train | Tail | 0.5248 | 0.5277 | 0.8027 | -0.0743 | 0.8138 | 22 |
| O | Prefix | Full | 0.3365 | 0.3377 | 0.8166 | 0.0145 | 0.8003 | 24 |
| O | Prefix | Tail | 0.5939 | 0.6078 | 0.8273 | -0.1411 | 0.9903 | 23 |
| O | Pair | Full | 0.4927 | 0.4830 | 0.7625 | 0.0058 | 0.7596 | 24 |
| O | Pair | Tail | 0.8008 | 0.8121 | 0.7584 | -0.0777 | 0.7830 | 22 |
| O | Solo | Full | 0.7001 | 0.6998 | 0.7989 | 0.0104 | 0.7857 | 24 |
| O | Solo | Tail | 1.0781 | 1.1140 | 0.7989 | -0.1189 | 0.9472 | 23 |
| O | TrainGap | Full | 0.2721 | 0.2710 | 0.7732 | 0.0052 | 0.7692 | 24 |
| O | TrainGap | Tail | 0.3384 | 0.3459 | 0.7098 | -0.0815 | 0.8321 | 23 |
| O | PrefixGap | Full | 0.2447 | 0.2421 | 0.7541 | 0.0056 | 0.7523 | 24 |
| O | PrefixGap | Tail | 0.2817 | 0.2974 | 0.6801 | -0.1066 | 0.8224 | 23 |
| O | PairGap | Full | 0.1692 | 0.1723 | 0.6784 | 0.0105 | 0.6625 | 24 |
| O | PairGap | Tail | 0.2535 | 0.2622 | 0.5928 | -0.0064 | 0.5901 | 21 |
| O | Factor | Full | 0.0688 | 0.0675 | 0.6446 | 0.0106 | 0.6494 | 0 |
| O | Factor | Tail | 0.0946 | 0.0994 | 0.5634 | -0.0142 | 0.5465 | 3 |

## Scope and next question

An isolated pulse accounts for a useful part of the full C displacement on this panel. Its response cannot be copied unmodified to explain the residual in a complete series. Removing the four predecessors changes the local timing history, the number of pulses and the energy of the recording together. A controlled follow-up could move those pulses well outside the test window while retaining their waveform identities, number and energy. The current experiment neither separates these mechanisms nor recovers groups without supplied edits. Continuous context effects remain possible.

## Reproducibility and limits

The test used PCG64 namespace 26122749. A separate four-encode engineering test verified that changing the other input in the batch did not change the repeated response. The 768 study inputs were distinct from one another, the engineering inputs and the 18,226 earlier input identities checked. Collection took 424.25 s. Maximum errors in clean pulse energy and the repeated projection calculations were approximately 3.331e-16 and 2.798e-14. For each draw and receiver, add back the missing clean pulse energies for each deletion, then take the range across versions divided by their mean. The maximum over all Matched crops was 5.270e-16. For Raw the median across draws of the larger receiver discrepancy was 0.277%, with maximum 0.499%.

An independent implementation reconstructed all native waveforms with a simultaneous least-squares projection for the Matched background. It checked times, edit support, energy, input digests and both spectral scores. Maximum pressure and spectral differences were approximately 7.966e-15 and 2.220e-15. Scalar verification of 4,608 effect rows and 864 direct forecasts gave maximum discrepancy 6.44e-15. Independent code recomputed the 384 transfer rows and all decisions. Separate checks covered 192 summaries, 504 per-draw outcomes, file identities and acoustic nulls. Budgets were one GPU hour, 30 CPU minutes of analysis and verification and 128 MiB of added files including the extracted bundle.

| Artifact | SHA-256 of original bytes |
| --- | --- |
| s45-model.json | `1e57f182e234cc0d81f6033fe34bdee9c15c3da7fdab6100f1698336cc4989ea` |
| s49-seal.json | `7f0f3156f26d5cfd38eac13244c6aa1928481a8094c663afc396cdb142632fb2` |
| s49-tracks.npz | `1bb84aafcdb1b9443238a8dc7586e3f6f6044264f222682139f420496b5d1fe6` |
| s49-ledger.json | `2eeb5d1171608481165caddd81f73c58aab2934277dbb88df8274bb26babf978` |

Extract the bundle without changing line endings. Run from that folder with assertions enabled. The tested environment used Python 3.10.10, NumPy 2.2.6, SciPy 1.15.3 and threadpoolctl 3.6.0.

```text
python -I -B s49_replay.py
python -I -B s49_verify.py
python -I -B s49_audit.py
python -I -B s49_check.py
python -I -B s49-diagnostics.py
python -I -B s49-scale.py
```

The archive supports input regeneration, spectral checks and numerical verification from stored projections. Re-encoding the waveforms requires the previous pinned engine, caches, inventories and local weights outside the archive. Input digests cannot establish independence from pretraining. W2, W v1.0 and all earlier stops stand. No field recordings or independent assessment data were accessed. An independent assessment through the coordinator is required for any field claim.
