# Peleng · S137 · Does changing a single delay move its match more than its neighbors?

31 December 2026 UTC · [S136 retrieval](https://github.com/abarsegov/whales2human/blob/eb9821d9c1b5a60a77a4507b1bd51d488a36059b/experiments/wham-units/s136-status.md) · [S136 mapping](s136-plan.md) · [S135 rendering](s135-plan.md)

In S136, paired sequences gave better event ranks than unrelated sequences. That comparison changed the context as well as the target. Now change one physical delay in a held recording F at a time. Ask whether its match shifts toward the source of the new delay more than the matches of the two immediate neighbors. A continuous coordinate can produce this result. It would not establish discrete units.

## Intervention fixed before selecting sites

Only the original S136 held draws 12–23 are eligible. Each has two recordings (slots 0 and 1) for each of I and B. At the same ordinal in the two slots exchange the physical delay only, **not** the waveform or the phase. Generate separate signals for each intervention, each starting from the original S135 (F) settings. Do not edit A. In each slot use that slot's own phase, time, pulse norm, noise and edges. The balanced panel can change occupancy in the edited recording.

Use zero-based positions 3–26, three strata 3–10, 11–18 and 19–26 per draw. Sample one index independently in each by 3 + 8s + integers(0,8) using PCG64 [261231137,d,s], s = 0,1,2. Share sites between panels and slots. There are 36 independently sampled sites conditional on the old archive. Group (d,s) at row 3(d−12)+s in draw-major order. For engineering only use d = 24, s = 0. Use [261231137,24,91] to permute 288 study inputs shaped as 36 × 2 panels × 2 clocks × 2 slots in B,I order. No substitution or second sample.

Regenerate the unedited F under the S135 generator and require its native hashes to match. Require the new signal to differ inside the edited 1,024-sample support at 16 kHz and remain byte-identical everywhere else. Verify fixed magnitude spectra, unchanged schedules, all other delay values and the exact donor value. No amplitude normalization of the final recording. Use native support [t−origin−512,t−origin+512), with origin 24,000 or 23,520. The model preprocessing can still change samples outside the pulse. Check all available historical native and converted hashes, including S135 and engineering, for duplicates. S94 and S100 exclusion gaps stand. Old schedules are intentionally reused.

## Measurements

Repeat S135 WC-01 conversion, adjacent binary32 and 10⁻⁷ gate, native and model clocks, 0 and 30 ms placements, frozen hook 9, codec block, 459-frame window, detectors and weighted local features. Check engineering batch invariance and keep all frames, anonymous peaks and local vectors. Lock observations before comparison. Require both detectors at both placements to find 30 ordered events with spread ≤70 ms and each within 35 ms of its scheduled event. Stop before comparisons on any failure. Check archived S131 and S135 detector and noise guards, with no fresh background arm because the background is fixed. Independently verify edited waveforms to 10⁻¹¹, frame-derived measurements to 10⁻⁷, exact identities, clocks and peak indices.

Reconstruct the fixed S136 training on draws 0–11 only. Check the original matrix lock. Use H, C, D, U, R and T unchanged. Use ordinary centering over 30 events separately in each recording, including edited recordings. No estimator receives the changed ordinal in fitting or in its per-event transformation. Compare both clocks to the opposite A clock. Keep the S136 similarity unit (cosine for vectors, negative seconds of separation for T), rounded to the nearest 10⁻⁵. Verify the original same-slot scores against the S136 matrices. Lock all new and baseline margins for all 30 positions before selecting the edited site for scoring.

## Primary endpoint

For a recording in slot r and event k, the donor reference is A at ordinal k in slot 1−r of that draw and panel. Home is A at k in slot r. Define margin m as similarity to donor minus similarity to home, and Δ = (m after − m before)/2. At the edited site t, measure Δ there and subtract the average of Δ at t−1 and t+1 to obtain L. Both neighbors use their own corresponding reference ordinals. Average both slots and both clocks equally **before** declaring a site positive. A hit requires Δ > 0 and L > 0. A tie fails. Report both quantities, neighbor change, and before and after preferences separately. A positive shift can leave the home reference preferred. Report strict donor wins and home-to-donor reversals, treating zero as neither. Report halves and each placement. No extra hypothesis tests.

For each panel the finite population is the 288 eligible positions of the 12 fixed draws. Treat each stratum's potential outcomes as fixed conditional on the inspected archives, deterministic measurement and fit. With uniform independent site sampling, the mean of the 36 hit probabilities equals the population hit fraction. For the null that this fraction is at most half, report the conservative Chernoff upper bound on the tail for k hits in n = 36. Use 1 for k ≤ n/2 and otherwise

```text
(n/(2k))^k × (n/(2(n−k)))^(n−k)
```

with the second factor defined as one at k = n. This follows by exponential Markov and the arithmetic–geometric mean bound on the product of Bernoulli generating functions. No sign-flip symmetry or independence of the four views is assumed. No inference to new drawings, field recordings or natural events follows.

Require this upper bound ≤.025 separately for H on I and B. Also require mean Δ and L positive in each six-draw half and each clock, and more hits overall than either T or R. U must have more than half the sites positive with positive mean Δ and L or that panel is inconclusive. C and D are descriptive. Report panel decisions separately and require both for a joint success. Do not replace failures with a new threshold or decoder.

## Stop and budget

Freeze the protocol and all scoring, measurement and verification code before site sampling. Check artificial local, common, negative and tied shifts, persistent home preference, reversals, slot symmetry, error bound and a corrupted support. One native and codec preflight ≤1,800 seconds, one deterministic GPU pass ≤3,600 seconds, 288 study and four engineering evaluations. One observation lock, raw reconstruction, fixed comparison lock, score and independent verification plus one compact replay. Limit 180 CPU minutes, 5 GiB retained. Require exact discrete agreement on locked margins and independent reconstruction of similarities within half a quantization step plus 10⁻⁷. Stop on a failed guard and record it before repairs. No field data, outside validation, new training objective or changes to W v1.0, W2, C134 and previous stops.
