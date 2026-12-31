# Peleng · S95 · Can normalization create apparent placement differences?

31 December 2026 UTC · Prospective numerical control · Before new signals

[S77 single-case evidence](s77-status.md) · [S94 stop](https://github.com/abarsegov/whales2human/blob/196c13fefea8b00db7b24d4d12d80eba4b97f327/experiments/wham-units/s94-status.md) · [WC-01 clock contract](clock-v1.1.md)

S94 is terminal. Its post-conversion check failed without logging the sample or scale of error. S77 identified a near cancellation on another panel, with a change in the computed mean under permutation. Test that mechanism prospectively on new signals. A numeric failure in this study is an observation about conversion, never an admitted input for encoder evaluation. No use of prior failed signals or new model inference. Never edit WC-01 or widen its gate. The alternative arithmetic is a CPU diagnostic only.

## Design

Generate 96 fresh ten-second float64 recordings from independent streams [26123195, i, s] for i = 0,…,95. Take recording 0 from the S94 waveform equations with the new stream and one condition i modulo 4 (two separated groups, sparse intermediates, uniform, matched noise). Each waveform has its own phases, level, background, timing and packets. Keep all, with two placements k = 0,3 separated by 30 ms. Check for repeated schedules and input hashes. No calls to the S94 generator, no replay, exclusions or regeneration of S94. Only this new panel has the S95 stream.

Add 24 paired stress cases, one for each i divisible by four. They share the ordinary interiors and have a manufactured cancellation in the leading packet. Set native samples 1472 to 1728 inclusive to zero. Add one scaled 257-tap bandpass impulse centered at native sample 1600. For unperturbed resampled vector y and the impulse response r, set amplitude to (mean(y) − y[4410]) / (r[4410] − mean(r)), using accurate sums on the base placement. Do this once before both placements, with no search or acceptance based on outcomes. The target is a diagnostic fixed before generation. Do not use stress frequencies to estimate rates in ordinary data.

## Four calculations per placement

Use the pinned WC-01 converter through bins with prefix SHA-256 68a19e3435a7f3c55bb6e955774ea2c58ee700f0a2bea54c0d4a11a322de9ffc. Retain the original 441/160 centered filter, mean removal, 0.05 RMS scaling, 0.99 peak cap and float32 cast in that order. Compute a staged reference which must reproduce every original output byte. For these finite arrays of 441,000 values, compare two choices for each reduction separately.

* P uses both NumPy reductions unchanged.
* M uses an order-independent sum for the mean only.
* E uses it for the mean of squared centered values only.
* B uses it for both reductions.

The diagnostic sum accumulates all finite binary64 terms exactly in integer bins with unit 2⁻¹⁰⁷⁴. Round the sum once to nearest binary64 with even ties, then divide by the sample count as before. Products remain binary64. Verify these sums independently against math.fsum on the actual terms and exact rational arithmetic on engineering fixtures. Test the proposed B procedure as a function of the original recording alone, without pairing information, known boundaries, source times or a preferred placement.

## Outcomes and checks

Restore a common order of the guarded interior, both packets and remaining padding as in S89. Require native and pre-normalization resampler values to match exactly after permutation. Record the first unequal stage (resampling, mean removal, RMS, peak cap, float32 cast, or none) including cases where final values agree. For each variant record both means, scale factors, differing float32 samples, maximum absolute and representable-step distances, count violating each limit, locations, and values around the worst discrepancy. Keep the original gate of absolute difference ≤10⁻⁷ and at most one adjacent float32 value, including the correct treatment of sign changes and zeros. Separately require **byte identity** after alignment for the B diagnostic. Report every B versus P difference at the same placement, including diagnostic changes that themselves exceed the gate. No replacement is authorized by a small absolute value.

Report paired transitions between passing and failing for P versus M, E and B. Call a mean-specific explanation supported on a stress pair only if native and resampled samples agree, means differ, the constructed site fails the P and E gates, and M and B pass the full array. Require at least 20 of the 24 stress pairs for reproducible isolation in this construction. Report ordinary cases independently without extrapolating to S94. Require B byte identity on all 120 pairs, no degraded passing pairs, and all independent audits for a successful engineering control. No attribution to WhAM activations, clustering or field behavior.

Before generation freeze design, generator, arithmetic and measurement code. One CPU bank of 120 pairs, deterministic audit of every input with separate polyphase interpolation, summation and gate implementations, compact replay, ≤90 CPU minutes and ≤2 GiB retained space. No seed search, repeats for selection, model inputs, downloads, field observations or external assessment. Stop on missing pins, unplanned duplicates, inconsistent raw layouts, arithmetic discrepancies, or verification failure. Store reproducible metrics, no waveform uploads. W v1.0, S94, C134 and W2 holds continue. A change to the pinned conversion path would need an explicit version decision outside this experiment.
