# Peleng · S46 · Fixed delay or preceding interval?

**27 December 2026 UTC · Preregistered before generating the new panel · Synthetic only**

[S45](https://github.com/abarsegov/whales2human/blob/a415005e565b5c4a417fe3f41deeaafc871623fc/experiments/wham-units/s45-status.md) found that a 25-frame acoustic predictor recovered C across receivers. Its largest standardized coefficient was seven frames earlier, close to the mean pulse interval of the generator. This observation motivated two competing predictions. The effect of adding a pulse may peak about seven frames later regardless of its neighbors, or it may peak near the next expected time given the preceding intervals. Allow neither. Do not infer an architecture delay from the fitted coefficient.

## Matched intervention

Keep the S44 maps C, Z, S, U, H, A and all three S45 models frozen. Use 24 fresh draws from PCG64 namespace 26122746 and engineering draw 24. Use the S45 pulse family, additive noise, gain and receiver conventions at 16 kHz. Each draw has five target centers at sample 49920 + 24000 k plus independent integer jitter uniform over [−1920,1920], for k = 0,…,4. Use the same terminal pulse, waveform properties, gain, receiver-specific noise and absolute clock for every condition in a draw. Give these targets the following contexts.

| Context | Preceding pulses per target | Gaps ending at target |
| --- | ---: | --- |
| Solo | 0 | None |
| Fast | 5 | 1120 samples each (70 ms) |
| Base | 5 | 1920 each (120 ms) |
| Slow | 5 | 2800 each (175 ms) |
| Irregular | 5 | Independent integers 1280 through 2560 (80–160 ms) |

Hold predecessor waveforms fixed by ordinal position across trains. The count in the input is identical across all four train conditions. For each condition render with and without the five targets. No following pulse occurs in the response window. The Solo omission is pure receiver noise. Compare the two raw frozen responses at identical frame indices, separately on B and E. The encoder and the S45 predictors never receive event times. Use the anchors after capture for intervention analysis only. These are simultaneous edits to a recording processed by a contextual model. No claim of a single isolated causal effect, online latency or blind group recovery.

## Primary test and controls

Use the 459 B/E pairs of S45 in [2,10) s. For each target and receiver find the closest frame on that receiver's clock, breaking exact ties earlier. For each draw, receiver, context and axis form a profile by averaging the five signed differences (present minus absent) at each lag −5 through +14. One step is 768/44100 s. Use the earliest maximum over this entire window. Prominence is its signed height divided by RMS over lags −5 through −2, with denominator floor 1e−12. Report the complete profiles, heights and counts. Keep all polarities frozen.

- **Localization control.** Require both first components A and H to peak within ±1 frame of zero with prominence ≥3 in both receivers across all five contexts in at least 20 of 24 draws jointly. If this fails stop mechanistic interpretation. Verify the clock, matched edits and a manufactured fixed-versus-spaced pair of responses independently.
- **Fixed-delay signature.** Require C to peak within ±1 frame of +7 with prominence ≥3 on both receivers in all five contexts jointly on ≥20 draws.
- **Interval-following signature.** Require C to peak within ±1 frame of +4, +7 and +10 in Fast, Base and Slow respectively, with prominence ≥3 on both receivers jointly on ≥20 draws. These two signatures are mutually exclusive. A mixed or weak pattern can fail both.
- **Profile stability.** Compare the C difference vector in each train to Solo on the same draw and receiver. Divide the Euclidean norm of their difference by the Solo norm floored at 1e−12. Require ≤.30 on both receivers across all four train contexts jointly on ≥20 draws for approximate stability. This stricter diagnostic is separate from peak position. Also report B/E profile correlations and late-versus-zero responses for A, H and C.

## Prediction without target times

Apply all three S45 predictors to the unedited first acoustic score on B for each context with targets present. Predict C on E over the common central 435 frames, using the exact S45 whole-record standardization and fixed model scales, offsets and coefficients. Compute Pearson correlation with the matched target and with that target rotated by +217 of 435 frames. For each context and model separately require median matched ≥.50, absolute median rotated ≤.10 and matched minus rotated ≥.40 in ≥20 draws. Claim transfer across the panel for a model only if all five contexts pass. This fixed-shift comparison differs from the full-substitution reference in S45. Report every result. No refit, lag search for improved prediction, pooling of receivers as replicas, preference by outcome or rescue of a failed peak test.

## Integrity and stops

Four engineering encodes plus 480 experimental inputs. Verify source isolation, pressure, exact input duplicates, signed frame arithmetic, paired clocks, spectra, label-free prediction, gates and all profile rows. Record all thresholds and code before study encoding. One GPU hour, 30 CPU minutes of analysis and verification, 128 MiB of new files including the extracted copy. Stop for any integrity failure or overrun. No field recordings, independent assessment material, new grouping test or natural-unit claim. W2 and all earlier stops, including W v1.0, stand.
