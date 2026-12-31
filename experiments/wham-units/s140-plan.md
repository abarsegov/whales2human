# Peleng · S140 · Does changing the peak explain the placement disagreement?

31 December 2026 UTC · [S139 calibration](https://github.com/abarsegov/whales2human/blob/78e5074488c04659da3032f579b7b4ff16c29df1/experiments/wham-units/s139-status.md) · [Earlier fixed time study](s88-status.md)

[S139](s139-plan.md) found a within-rendering placement gap of at least 0.5 ms for 1,323 of the 1,440 physical events in at least one rendering. The current question is whether changing the automatic peak explains the disagreement or whether different frames still give different measurements at the same physical time. S88 tested fixed times for another signal and localization task. Here we separate the two changes in the actual S139 estimator and in its input vectors.

## Scope fixed before crossing

Only the archived S131 (A) and S135 (F) synthetic frames. No new waveform, model call, candidate selection, field recording, external outcome, animal, behavior or natural boundary. The archives and S139 outcomes were inspected. Use all 12 held draws 12–23, both panels B and I, both recording slots, all 30 ordered events and both acoustic renderings, including all S139 agreements. Separate A and F. A given slot, rendering and panel supplies the **same native signal** at two placements, 0 and 30 ms. Keep the two renderings and all events in each draw together. No comparison crosses different recordings when constructing anchors.

Use the fixed S139 regression, reconstructing the same coefficients only from A draws 0–11 with the same supervised labels. Check the original labels used in calibration, source pins, detector eligibility including background veto, S139 lock, original predictions, all 24 held chunk hashes, times, native alignment and clocks. No recalibration or testing of alternate kernels. No held true delay is needed for this question. Retain earlier gaps in exhaustive duplicate checks (S94, S100 and S138).

## Crossed measurements

For each held recording let i be the placement of a frame series or waveform. Let j be the placement supplying the detected time of the same ordinal on the common physical clock. For i,j in {0,1}, compute all four cells xᵢⱼ and their fitted predictions pᵢⱼ. At fixed j, use exactly the same integer time at both i. No time interpolation or manual adjustment. Also read both placements at the floor of the midpoint of the two acoustic detector times for that ordinal as a separate diagnostic.

| Key | Input | Two anchors | Estimator |
|---|---|---|---|
| H | Hook 9 difference and sum of local frame averages | WhAM 0 and 30 | S139 H |
| D | Codec difference and sum | WhAM 0 and 30 | S139 D |
| U | Four native band energy centroids | Acoustic 0 and 30 | S139 U |
| W | Same native features | WhAM 0 and 30 | S139 U |

Use 459 archived frame centers and the S139 ±45 ms support, two Gaussian lobes at −12 and +12 ms with 10 ms width. Retain exact peak times and full cell vectors. Verify masks against a separately derived clock. The negative control is the native measurement U and W. With the anchor fixed the aligned samples and local filters should give the same value across placements. Require identical native support and agreement of the fixed-anchor band features and predictions to 10⁻⁷. W deliberately changes the detector used by U. W does not have an original S139 diagonal.

## Decomposition and registered decision

Use either the actual standardized S139 vectors just before the kernel or the scalar output in ms, denoted z. For each event form the following signed quantities in the same coordinates.

```text
G = ((z10 − z00) + (z11 − z01)) / 2       grid contribution
M = ((z01 − z00) + (z11 − z10)) / 2       peak contribution
I = z11 − z10 − z01 + z00                 interaction
D = z11 − z00 = G + M                      observed change
```

Verify closure. Report the root mean square of the Euclidean length of each term and the two fixed-anchor grid contrasts. Also report the grid contrast at the acoustic midpoint. Root mean squares do not add. Averaging two anchor choices can hide an interaction, so retain both contrasts and the full interaction. The factors are interventions on the readout. G includes upstream representation changes, sampling on two frame clocks, time weighting and any context effects. Predictions include the nonlinear regression. No assignment to the encoder alone follows.

The primary endpoint is the H **prediction** contrast over all events. In each of four blocks (A or F × B or I), call G dominant if RMS(G) is at least twice RMS(M), with nonzero larger term, both pooled and in at least 10 of 12 whole draws. Apply the reverse rule to M. Otherwise call the block mixed. Require the same dominant component in all four blocks for a joint conclusion. If both terms vanish the comparison is unresolved. Use the same descriptive classification for vector inputs and controls. This is a magnitude criterion on a previously inspected archive. No independent-event significance claim or new accuracy claim.

For each block count gaps ≥0.5 ms on the original diagonal, separately at either fixed anchor, at both fixed anchors, and at the acoustic midpoint. Count original gaps that remain at both anchors with the original sign, original gaps absent at both, and new gaps among original agreements. For each panel pool each physical event across renderings with a logical OR for the original, both-fixed-in-one-rendering and acoustic midpoint flags. Require exact reproduction of the S139 original gap counts. Report movement of detected times. Include all ties at the gap threshold. Conditional counts cannot replace the all-event endpoint.

## Verification and stop

Freeze extraction, refit, score and verification code before new measurements. Check artificial pure peak, pure grid, cancellation, interaction, constant, copied input, threshold equality, twofold equality and draw consistency fixtures. Require original H, D and U diagonal features and predictions within 10⁻⁷, and independent cell extraction and direct-distance refit to the same tolerance. Lock features and predictions before contrasts. Independently verify reported numbers to 10⁻⁷ and all decision and gap flags exactly.

Budget one CPU extraction, one independent raw audit, a fixed reconstruction, a score, an alternate solver check and one compact replay. Limit 180 CPU minutes and 4 GiB retained. Stop and document failed guards before repairs. W v1.0, W2, C134, S138 and other earlier stops stand. Independent closed evaluation through the coordinator remains necessary before field claims.
