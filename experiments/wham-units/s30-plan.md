# Peleng · S30 · Does local temporal evidence rescue the order of spectral signs?

**26 December 2026 UTC · Prospective synthetic test · Lock before rendering or evaluating S30**

[S29](s29-status.md) ruled out a sufficient fix from constant shifts of the existing signed scores on its examples. A local comparison can change their ranking. Keep the WhAM block, acoustic supervision, regression coefficients and pulse times fixed across the four rules below. Test **one** local estimator against its unsmoothed and unsubtracted controls. A second diagnostic asks whether an observed change can be located when the corresponding unaltered recording is also supplied.

## Source and frozen readouts

Use exactly the [S29 source](s29_source.py) and [acquisition design](s29-plan.md) with new PCG64 SeedSequence([26122730, i, stream]). Use 0–23 as test and 24 for engineering. Binary and Spread share random signs at irregular 80–160 ms intervals. Plus and Minus are constant. FlipPlus and FlipMinus change one hidden interior pulse of the corresponding constant train. Noise contains the shared pulse-free background. Require unchanged pressure outside each inverted pulse and matched support energy. A and B use different receiver errors. E advances the crop of A by 7/16 s while preserving the absolute [6,10) scoring interval.

Use frozen S28 regressions (SHA-256 `a793cf3abca900a4c177c93780365ba2e6061d4618a55683059ab990bc2f9d29`) and S29 training references. Seal the references from the original 5,520 training frames before generation. The selector receives neither pulse times nor a pairing, mark labels or condition-dependent instructions. It sees 230 retained frames per record, about 17.4 ms apart. Maintain the original S28 total power estimates and the identical peak mask across all variants of a given encoder. Use threshold ≥2, suppression within 50 ms inclusive and the original tie order.

## Estimator

For H (WhAM block 10) and D (codec), let g be the signed power prediction with the fixed global training reference G from S29. Define s at each frame by a weighted mean with weights (1,2,1) on the previous, current and following frame. Define b by averaging the two frames **two steps** away on either side. At either edge drop unavailable terms and renormalize. Do not wrap, pad or shift the clock.

| Variant | Signed score |
|---|---|
| G | g |
| S | s |
| C | g − b |
| T | s − b |

The two-frame distance is about 34.8 ms, shorter than half the minimum pulse interval and outside the half-width of the direct power window. It is a design choice for this source. **H-T** is primary, H-G the baseline. H-S and H-C isolate the two operations. Keep all four D variants, raw two-band P and the HR-T control. For HR-T use the shifted-training-target WhAM signed prediction with the T operation but use H peak times, so that the negative control must classify the same events. Positive means the lower band dominates, with zero assigned positive. No fitting, lag selection, alternative kernels or choosing a winner after seeing test outcomes.

## Single-record gates

Use the [S29](s29-plan.md) time, sign, switch, constant and isolated gates unchanged. Evaluate all 24 draws in A, B and E. Require the same draw to pass all three views. Order requires timing and signed-event F1 ≥.90 and adjacent directed change F1 ≥.80 on **both** Binary and Spread. Constant requires signed-event F1 ≥.90 with zero switches on **both** Plus and Minus. Isolated requires timing and signed-event F1 ≥.90 and exactly two changes, both correct, on **both** FlipPlus and FlipMinus. Count any Noise peaks by view and count the intersection of all positive gates.

Recompute the S29 time-and-adjacency prerequisite and strict-extremum feasibility bound **for each score separately**, including independent enumeration of every distinct sign split without applying a fitted offset. Report counts by polarity and jointly, and false switches under both constant signs. An arm passes reliability if Order, Constant and Isolated each reach ≥20/24 and Noise calls are ≤3/24 for each view. A useful rescue requires H-T to pass reliability, gain at least five net Isolated draws versus H-G and lose at most two Order draws. Report H-G to H-T paired gains and losses on Order, Constant, Isolated, feasibility and freedom from spurious switches. No comparator rescues H-T.

## Matched diagnostic after single-record proposal lock

For each polarity, arm and view, take only peaks selected in the **constant** record. At those same frame indices subtract the corresponding constant signed score from the flip signed score. Choose the largest absolute difference, earlier frame on ties. Abstain if no candidate or maximum ≤1e−10. Count a hit only if the winning peak lies within one frame of the altered pulse and the difference is negative for FlipPlus or positive for FlipMinus. Record the share of the sum of squared differences across those candidate peaks at the true matched peak, zero if unmatched or abstaining. No true pulse location enters selection. Report hits in each view, joint hits by polarity, hits on both polarities in all views, and the median across 24 draws of the minimum share over these six cases. Matched localization requires ≥20/24 joint hits across both backgrounds and all views. This diagnostic uses an extra recording and cannot grant a single-record pass.

## Integrity and stop

Four engineering encodes and 504 fresh study inputs, within one GPU hour, 25 CPU minutes of analysis and 256 MiB new files. Keep all S29 integrity checks and include S29 in input deduplication. Verify clocks, finite projections, pooling, matched sources, training references, compact hashes, independent source and acoustic replay, all masks, gate counts, feasibility and paired localization independently. Before use, check kernels on constant and affine inputs and edge cases. Fail closed on disagreeing decisions, arithmetic error, bad provenance or overrun. No tuning on these draws. Only synthetic sources and local frozen weights. Earlier stops and field restrictions remain.
