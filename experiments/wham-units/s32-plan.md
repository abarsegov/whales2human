# Peleng · S32 · Can one recording reveal a hidden grouping rule?

**26 December 2026 UTC · Prospective synthetic test before generation**

[S31](s31-status.md) used a matched reference and found no special response at one spectral boundary. Return to single recordings. Test a dependency that is absent from every one- and two-pulse distribution. Separate the ability to find groups from the ability to infer that their generating law imposes an exact constraint. This is a targeted search over product rules on acoustic signs. It cannot establish generic unit discovery.

## Source

Use the [S31](s31_source.py) two-carrier source at 16 kHz with constant pulse energy, independent carrier phases, 80–160 ms spacings and exact clocks. Use PCG64 SeedSequence([26122732, draw, stream]). Draws 0–23 are independent tests, 24 is for the repeatability check only. In the full 11 s source take stream 0 for times, 1 for phases and gain, 2 and 3 for A and B background and 8 for the noise scale, all as in S31. E and F advance the A and B crops respectively by 7000 samples. Analyze the fixed absolute [6,10) interval independently in every view. Use no supplied timing in the search.

From stream 4 draw one fair sign per pulse, then one independent magnitude uniform on [0,.9] per pulse. Stream 5 draws an offset uniform on {0,1,2}, then an orientation q uniform on {−1,+1}. Starting at that zero-based offset, form disjoint full triples across the whole source. Keep all pulses before the first and after the last triple independent. The detector receives neither the offset nor q. For each full triple keep the first two signs and set the third to q times their product. Every single sign and every pair of signs remain fair and independent even given q and the grouping.

| Case | Acoustic contrast marks |
|---|---|
| Binary | Constrained signs times .9/√3 |
| Exact | Same constrained signs times the continuous magnitudes |
| Near, Broad | As Exact with a smooth conditional density, using τ = .02 and .30 respectively |
| Coin, IID | Original independent signs at the Binary and Exact magnitudes respectively |
| Drift | Stationary Gaussian AR(1) with coefficient .85 mapped by .9 × (2Φ(x) − 1), where Φ is the standard normal CDF. Use stream 7, first innovation as initial state and multiply subsequent innovations by √(1−.85²) |
| Noise | Same projected receiver background, no pulses |

For each triple with absolute magnitudes m1,m2,m3 draw one uniform variate from stream 6, shared across both smooth versions. Invert the constrained third sign if that variate is below (1−∏ tanh(mj/τ))/2. This gives a smooth joint density proportional to 1 + q ∏ tanh(zj/τ) on the same cube, with identical marginal and pair distributions as Exact. The smooth versions **also have genuine group boundaries**. Only the strict law is absent. No rejection of inconvenient draws. Exact shared inputs from the coupling are part of the test. Check them explicitly and reuse a single encode per identical 10 s input. Each alias must be within a single draw and view among Exact, Near and Broad (or an accidental exact identity of a sign sequence with its independent control, recorded explicitly). Reject any other duplicate or overlap with tracked prior inputs through S31.

## Blind decisions

Use the same frozen block 10 projection H-G, shifted-target HR-G, codec D-G and direct two-band power P as S31, unchanged training and references. Primary H-G. Use the same ≥2 relative power threshold, greedy 50 ms suppression and sign of the global-reference score, zero positive. Lock forecasts and peaks for every record. For each ordered list of peak signs independently search lengths k = 2,3,4 and starting indices a = 0,…,k−1. These nine possibilities and their two possible orientations are the entire search. Use disjoint complete blocks from a with no padding. Ignore candidates with fewer than six complete blocks.

For a candidate with n blocks let e be the smaller count among positive and negative block products. Estimate q by the majority product, positive on a tie. Use the two-sided binomial tail b = min(1, 2 × Σ(j=0..e) choose(n,j) / 2ⁿ). Minimize b, breaking ties by smaller k then smaller a. Call a group rule if 9b ≤ .05. No candidate means no call. The score is a search statistic. A binomial false-call argument applies only to ideal independent fair signs conditional on their count. Real readout errors, imbalance and serial dependence can invalidate it. Use the controls below.

Seal candidates and calls without target access before scoring. For each of Binary, Exact, Near and Broad, compare to the source triples whose three centers all fall in [6,10). Count a predicted group as matched only when k = 3 and all three peaks fall within one frame (768/44100 s inclusive) of the corresponding centers in order. Matching is unique given the spacing. Group F1 is twice the match count divided by predicted plus actual group count. A located rule needs F1 ≥.90 and the correct q. A detection additionally requires the call. Report calls and locations separately. Require success in all four views of a draw. Report false-call draws with **any** view positive for each of Coin, IID, Drift and Noise. Report any-view declarations for smooth alternatives even if at the wrong grouping. Also run the identical search once per case on true event order and true signs after the lock, a diagnostic oracle with no supplied grouping. Report counts of selected lengths. No oracle result rescues an arm.

## Decisions and overlap limit

A reliable single-record grouping detector requires ≥20/24 joint detections in **both** Binary and Exact and ≤3/24 any-view calls **each** on Coin, IID, Drift and Noise. A strict-law interpretation additionally requires ≤3/24 calls each on Near and Broad. Report Exact versus Near separately. Detecting a genuine smooth dependency is not itself a grouping error. No distinction between a finite and continuous set of possible magnitudes can be inferred from signs alone.

Before using any measured outcome, bound the possible gap between probability of accepting Exact and probability of accepting Near, even for an ideal observer of a complete recording. Conditional on the number N of complete triples the coupling produces identical sources with probability ((1+μ³)/2)ᴺ where μ = (τ/.9) log cosh(.9/τ). Use the maximum possible N under the timing law for a uniform bound. This is a population limit for this source model. Separately count fully shared 11 s waveforms and equal 10 s inputs by view, verify equal proposals for equal inputs and derive the maximum empirical detection minus false-call count possible from these identities alone. No claim about broader classes of signals.

## Budget and integrity

No new training, calibration, layer, smoothing choice or threshold. At most 768 logical study inputs and four engineering encodes, one GPU hour, 25 CPU minutes for analysis and checking, 256 MiB new data. Require exact engineering repeatability, source and clock replay, pooling, finite features, relative pulse-energy error below 1e−10, verified aliasing, independent reconstruction of scores, peak masks, candidate choices, group matching, tables and decisions. Verify the search on toy sequences and against direct enumeration. Stop on verification failure, overrun or failed gate. No optimizing on these draws. Only synthetic inputs and local weights. Earlier stops and field restrictions stand.
