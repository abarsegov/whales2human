# Peleng · S49 · Can an isolated displacement predict the response in context?

**27 December 2026 UTC · Synthetic only · Locked before generating study inputs**

[S48](https://github.com/abarsegov/whales2human/blob/2df693a16f27d1041a697e2503f1ccd7175ca6ce/experiments/wham-units/s48-status.md) found that a local sixth pulse was unnecessary for detecting the response to moving the fifth pulse. The first four pulses were always present. A delayed response to the fifth pulse, including nonlinear or noisy changes of gain, could give the observed pattern. Test this explanation prospectively using a factorial deletion and a prediction across receivers without fitting a scale, lag or model.

## Inputs

Generate 24 fresh scene draws in PCG64 namespace 26122749. Index 24 is for engineering only. Use the same synthetic distributions, FIR, 16 kHz grid, pulse identities within draw, gain, background levels, independent receiver noises, 7,000-sample crop offset, jitter and signed displacements as S48. The five series per scene are spaced 1.5 seconds apart with ±40 ms jitter. Each original series has positions in ms relative to its final reference

`−600, −480 ± f, −360, −240, −120 ± n, 0`.

The two offsets have independent random initial signs and magnitudes from 320 to 640 samples inclusive. Hold f fixed. Flip the sign of n for all five series to move the fifth waveform by 40–80 ms. Keep the waveform and its two positions identical across contexts.

| State | Earlier four | Sixth | Pulses per scene |
| --- | --- | --- | ---: |
| Train | Yes | Yes | 30 |
| Prefix | Yes | No | 25 |
| Pair | No | Yes | 10 |
| Solo | No | No | 5 |

The input index is twice the state index in table order plus the edit bit. Solo means one pulse per series. Other isolated pulses remain elsewhere in the recording. Deleting events changes both energy and event count. Under Matched project each noise trace off three disjoint vectors, the signed displacement, the train of all earlier pulses and the train of sixth pulses. Add the resulting noise to all versions within receiver. Within a draw, policy and receiver, verify a relative range below 1e−10 for Matched crop energies after adding back the known clean energies of omitted pulses. Raw reuses unprojected noise. No equalization of recording levels or learned correction. Only scenes count as replicates.

## Measurements and controls

Keep the frozen S44 maps, S45 predictor L12 and S48 clock and scoring conventions. Use 459 paired frames and 435 central frames after taking 25-frame windows. For C (WhAM mark), H (first WhAM component) and A (first power spectrum component), use one population mean and scale across eight versions and all 459 frames per draw, receiver and noise policy. L predicts C from A. R is C minus L. O repeats the subtraction with separate recording normalization. No reference times enter the encoder or the regression. These are paired intervention tests with a known edit sign. They do not perform blind segmentation.

For each state compute D as edited minus original. For each target X in Train, Prefix, Pair define XGap as (D_X − D_Solo)/2. Factor is (D_Train − D_Prefix − D_Pair + D_Solo)/4. Factor tests for an interaction of the two contexts in their effect on the displacement. Both gap and interaction measures use the same scale for differences as S48. For additive isolated responses all four contrasts vanish on common scales.

- Full uses all 435 frames. Tail uses the same five sets of 15 midpoint-clock frames starting at the nearest frame to each reference, ties earlier, even when the sixth pulse is absent. Concatenate to length 75. Rotate E by +217 or +30 respectively for shifted controls.
- An effect hits if both receiver RMS values are ≥.10 and cosine(B,E) minus cosine(B,rotated E) is ≥.30. Both cosines are zero if either RMS <1e−10. Require negligible A displacements on Tail and negligible A and L gaps and Factor on both regions (RMS <1e−10). Require joint A displacement hits on Full across all states and noise policies in ≥20 draws.
- As in S48, check L12 prediction from B's A to E's C using separate normalization and averaging the two edit versions within draw. Require median matched Pearson ≥.50, absolute median rotated Pearson ≤.10 and paired advantage ≥.40 on ≥20 draws for each state and noise policy. If this control fails, withhold mechanistic interpretation of R and O. C has no L12 dependency. Failure of the acoustic A control precludes all interpretation. Numerical integrity failure stops the study.

## Direct prediction without any gain or timing fit

Use the displacement on Solo at the opposite receiver to predict the target displacement. For target vector x and prediction y, compute

`gain = 1 − sum((x−y)^2) / max(sum(x^2), 1e−12)`.

Positive gain beats a zero displacement prediction. Require positive gain in **both** directions and cosine(x,y) exceeding cosine(x,roll(y)) by ≥.30 in each direction, with the same positive rotations as above applied to the predictor. Set cosine to zero if either norm is <1e−10. A forecast must also have hits on Solo and the target. Apply separately to C, R and O on Full and Tail, for Train, Prefix and Pair, under both noise policies. The per-row forecast flag records the gain and cosine rule before hit checks.

As a descriptive check, let shared be the mean product of the target's B and E displacement curves. For shared ≥.01, report q = 1 − mean((D_X,B − D_Solo,B) × (D_X,E − D_Solo,E)) / shared. Store zero and exclude from descriptive summaries when shared <.01. This is a ratio of cross-receiver products. It can exceed one or be negative. Different recording origins and receiver noise make it an imperfect guide to common signal. It cannot overturn a forecast decision.

## Decisions, budget and stops

All affirmative decisions require ≥20 of the **same 24** draws passing Full and Tail, with both noise policies. No voting across sensors, series, axes or noise versions. Report all component counts.

1. For each state, gap and Factor report S48-style reproducibility requiring R and O simultaneously. Persistence requires all four state hits jointly on R and O.
2. Test direct forecasting for each of the three targets separately on C, R and O. The primary test is Train jointly on C and R. Generalization requires all three targets jointly on C and R. Scale robustness additionally requires O on all three. A positive result supports useful prediction with an isolated response. It does not establish that the entire response is additive.
3. Report reproducible TrainGap, PrefixGap, PairGap and Factor even if forecasts succeed. A failed forecast alone can reflect noise or amplitude differences. A passed contrast may reflect level, density, normalization or model context. Neither implies discreteness. No model or threshold selection from these results.

Freeze implementation before encoding and seal projected traces before outcomes. Four engineering encodes then 768 distinct study inputs. Check prior digests, waveform support, energy, clocks, projections, independent spectral reconstruction, measurements, gates and file identities. Budget one GPU hour, 30 CPU minutes of analysis and verification, 128 MiB of added files including archive and extracted copy. Stop on budget or integrity failure. W2 and prior stops including W v1.0 remain in force. No field recordings, independent assessment material or claims about natural units. A separate closed test through the coordinator is required before field inference.
