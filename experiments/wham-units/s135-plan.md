# Peleng · S135 · Do the same errors persist under independent acoustic rendering?

31 December 2026 UTC · [S134 observations](https://github.com/abarsegov/whales2human/blob/a154ee4cd49d5b7fe3e2dbf373549b0267a11f8d/experiments/wham-units/s134-status.md) · [S131 measurements](s131-plan.md) · [Error model limits](s134-proof.md)

In S134 the shifted WhAM windows sometimes agreed on the wrong physical sign. Do those errors still coincide when the **same full sequence of signed delays** is carried by different pulses, timing and noise? This is conditional replication with previously inspected rendering A and new rendering F. All physical paths are reused by design. There is no new independent population sample, no proposed latent boundary and no revised calibration.

## Locked manipulation

Use both pulse panels of S131. I contains independent uniform signed delays. B has three events in each signed interval. For every one of 24 draws and two recordings, preserve both 30-value delay vectors bit for bit. Keep every path. Freshly render both with S131 methods. At 16 kHz use PCG64 [261231131, draw, 100 × recording + stream] for the old physical streams 1 and 7 only. Use PCG64 [261231135, draw, 100 × recording + stream] for fresh timing, level, phases and noise scale (3), background (5) and remote packets (6). Share these nuisance settings across laws within a rendering. Reuse no waveform. Include N, the matching background-only panel. Require exact old delays, new times and no repeated recording schedules among any checked historical or new recording. Reserve draw 24 for the three engineering cases with one repeated input. Use seed [261231135,24,91] for anonymous indexing.

Repeat the two S131 placements 0 and 30 ms at fixed remote packets. Keep WC-01 conversion, model clock, frozen checkpoint, coarse hook index 9, unchanged codec block, 459-frame crop, detectors and ±45 ms features. Use exactly the S131 rank maps and the two S125 polarities H2 +1 and acoustic U −1 as in S134. No fitting or adaptation. Check available historical native and codec hashes including all S131 inputs and engineering cases. S94 and S100 have incomplete exclusions. Require the original exact native clock and the adjacent binary32 and 10⁻⁷ codec guard, and engineering batch invariance.

## Eligibility before scores

Preflight before model inference. Freeze all scoring rules and programs before generating any new input. Retain each anonymous frame file and lock peaks, uncentered scalar responses and empirical rank numerators before reading the new assignments for scoring. Require independent reconstruction of the generator, clocks, codec checks and features. Require the S131 audit and S134 baseline counts. Detector spread across placements and detectors within each rendering must be ≤70 ms, all 30 peaks per signal input within 35 ms of assigned times and each background-only recording ineligible by the original synchronized criterion. Report individual detector counts including N. If any of these checks fail, stop before comparison. Do not silently drop recordings, realign peaks or regenerate data.

## Endpoints

At a placement code a wrong sign as 1, and a correct answer or an abstention as 0. Report abstentions separately, never give them correct credit. For H2 any abstention blocks affirmative claims on its panel. Use a₀,a₃₀ and f₀,f₃₀ for these binary error indicators. Use identical event positions within recordings for all observed comparisons. The following quantities are means over events, recordings within a draw, then draws, with equal weights at each level.

* Within-rendering double error W = mean[(a₀ a₃₀ + f₀ f₃₀)/2].
* Across-rendering double error X = mean[(a₀ f₃₀ + a₃₀ f₀)/2]. Opposite clocks isolate the rendering change at the same placement separation.
* Primary contrast D = W − X = mean[(a₀−f₀)(a₃₀−f₃₀)/2]. Report all four components and within/across sign conflicts, nonzero agreements, errors among agreements, missing calls and chance of another error when the first call is wrong. For the last endpoint symmetrize the two directions. If no denominator, leave it undefined.

Use 24 draw-level values, never 1,440 independent trials. For H2 on I and B separately count draws with D strictly above one percentage point. This development threshold corresponds to at least two net double-error counts in 120 ordered comparisons. Report the one-sided fair-coin tail including equality, with ties as failures. This is a test of the null that each independent draw has probability at most half of clearing that margin conditional on the fixed old data. It is not a test of the mean or a random exchange of render labels. Additionally require positive mean D in each 12-draw half and mean D > .01 overall. Report the complete draw distribution. U is descriptive.

## Secondary reference for shared mistakes

For I and B compare X with re-pairing the **entire** second rendering across draws in the original event order, always keeping both records and both placements together. For M, repeat on B after aligning each recording by sign, magnitude interval and original occurrence within the cell as in S134. Require three of each cell. Use the 0, .125, .25, 1, 3 and 5 ms edges and negative sign first. M changes only the permutation reference. It leaves the actual paired statistic fixed.

Form the 24 × 24 matrix of cross-render double-error sums over 120 terms. Use its diagonal sum as statistic. PCG64 seed 261231135 gives 32,767 independent permutations of arange(24), one call each. Use the same permutations for all tests. Compute the upper tail with ties and the original identity added once. Report the contrast from the exact uniform permutation mean for all draws and each half, each centered separately. A positive reference result requires both half contrasts positive. Use .05/5 = .01 per comparison for the two primary and three secondary H2 comparisons, never pooling I and B. U has no inferential decision.

The secondary reference assumes exchangeability under permutation of whole fresh error vectors conditional on the old vectors. It compares corresponding paths with other paths. Re-pairing can break legitimate dependence on delay values, even within the signed cells of M. Neither a positive result nor its absence identifies the source of shared errors. Positive D indicates that differences between the two renderings persist across clocks. It cannot isolate any particular nuisance variable. All empirical conclusions remain conditional on A and the selected paths.

## Controls, limits and stopping

Verify identical error patterns, a rendering-specific failure, opposing differences across clocks, zeros, ties, the direction of the conditional probability, a constant permutation matrix and deliberate misalignment on small fixtures. Independently reproduce all counts, integer statistics, tails and decisions, rederive the measurements within 10⁻⁷ and native synthesis within 10⁻¹¹. Stop on failed guards or discrepancies and record them before repairs.

One preflight ≤1,800 seconds, one deterministic GPU pass ≤3,600 seconds (288 analysis inputs, four engineering evaluations), one observation lock, raw audit, score and independent verification, one compact replay. Limit 180 CPU minutes, 5 GiB retained. No new field input, closed evaluation or modifications to W v1.0, W2, C134 or previous stops. No discovery or transfer claim.
