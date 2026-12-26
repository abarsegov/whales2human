# Peleng · S29 · Does within-record centering cause spurious spectral switches?

**26 December 2026 UTC · Prospective synthetic intervention. Lock before reading training features or generating S29 inputs.**

[S28](s28-status.md) recovered irregular pulse timing but produced switches under a constant sign. Its centered linear regression forces the mean predicted signed power to the same intercept in every record. Test the contribution of that choice while keeping the frozen encoder, regression slopes, power tracks, event locations, frequency bands and clock unchanged. No refit or parameter selection. Require both constant polarities and a matched exception to each one.

## Source and pairing

Use the [S28 renderer](s28_source.py) with NumPy PCG64 SeedSequence([26122729, i, stream]) and S28's 16 kHz clock and noise schedule. Draws 0–23 are test, 24 is engineering. Stream 0 starts at an integer in [640,1919], then draws 200 increments in [1280,2560] inclusive, retaining centers below 175360. Stream 4 draws signs as 2 × integers(0,2,size=n) − 1 then magnitudes uniform on [.15,.85]. Keep the same gain, phases, timings and receiver errors across conditions. Three views are A, independent error B and an A input starting 7/16 s earlier E with the same [6,10) absolute scoring interval.

* Binary and Spread reproduce [S28](s28-plan.md) on new draws. Binary magnitudes are c = √((.15² + .15 × .85 + .85²)/3). Spread varies magnitudes at fixed signs. Noise omits pulses.
* Plus and Minus hold the contrast constant at +c and −c, respectively.
* Among pulses with centers in [6,10) s, stream 5 chooses one index uniformly excluding the first and last, using integers(1, count−1). In FlipPlus and FlipMinus reverse just this pulse in Plus and Minus respectively, sharing the index. Require identical samples outside its support, a changed local segment, matched support energy and identical nuisance draws. This inserts two changes without moving an event.

## Frozen offsets

Read only the 24 original training feature archives to compute references. Pin [S28 coefficients](s28-status.md), SHA-256 `a793cf3abca900a4c177c93780365ba2e6061d4618a55683059ab990bc2f9d29`. For H (WhAM block 10), D (codec) and HR (shifted training targets), let Z = XW be the two raw linear projections on native frames. Let b be the S28 intercept and R the mean Z across the 5,520 original training frames. Seal R before S29 generation.

1. **L** uses Z − mean(Z) + b, exactly the centered S28 convention.
2. **G** replaces only the signed contrast column by Z₂ − R₂ + b₂. This is the primary intervention. Only its offset changes. No target information enters G.
3. **M** replaces only the signed contrast column by Z₂ − mean(Z₂) + mean(P₂). This auxiliary diagnostic supplies a scalar acoustic measurement from the same test record. It is neither a purely neural readout nor an upper bound.

Run H-L, H-G, H-M, D-L, D-G, D-M, the original HR and the direct two-band power P. No orientation flips, new layers or other scales. For each record take the [S28 exact selector](s28_select.py) at normalized power ≥2 with 50 ms suppression. Preserve the same peaks for L, G and M. Sign is positive on equality. Seal all scores and peaks before truth replay. Selectors receive no case-dependent logic, event times, latent signs or exception indices.

## Outcomes per arm

Keep S28's one-frame inclusive timing tolerance, uniqueness, event F1, signed event F1, adjacent directed switch F1 and empty-set convention. Every positive count below is out of 24 draws and requires the same draw to pass in all three views.

* **Order** requires timing and signed F1 ≥.90 and switch F1 ≥.80 on both Binary and Spread. Report each condition and the intersection.
* **Constant sign** requires signed F1 ≥.90 and zero proposed switches for both Plus and Minus. Report each polarity, their intersection, number with any spurious change on either polarity in any view, and false switch counts per view.
* **Isolated exception** requires timing and signed F1 ≥.90 and exactly two proposed changes, both correct, for both FlipPlus and FlipMinus. No other switch may be introduced. Report both polarities separately and jointly.
* **Noise** counts records with any peak by view. Reliable order recovery requires ≥20/24 for each of Order, Constant sign and Isolated exception, plus ≤3/24 noise calls per view. Also report the number passing all positive requirements on the same draws.
* **Primary comparison.** For H-G versus H-L count paired gains and losses for each of the three positive gates and for freedom from any spurious change on the two constant conditions. A useful correction requires a net gain ≥5 on constant sign, no more than two draws lost on Order or Isolated exception separately, and reliable order recovery for H-G. Report partial effects regardless of gate. No other arm rescues this decision.

## Can any additive correction preserve an exception?

For a standalone bound, allow a different real offset per record and view without applying it. Keep all selected times fixed. In a flip case it is necessary that timing F1 be ≥.90 and three consecutive selected peaks match the exception and its immediate true neighbors. The exception's signed score must also be the unique minimum among all selected scores for FlipPlus, or unique maximum for FlipMinus. Otherwise no threshold can isolate only that opposite pulse while keeping exactly two correct directed changes. Conversely these conditions suffice because every matched sign can be made correct and every other selected peak can take the background sign. Report counts with timing and adjacency alone and with this additional strict inequality, per polarity and jointly across all views. Use the L scores for each neural family. This is a feasibility bound, never a rule for deployment. Do not choose offsets from truth.

## Integrity and stop

Four engineering encodes and 504 test inputs. Check the S28 clock and pooling, repeatability, crop overlap, relative energy error <1e−10 and input uniqueness within this study and against S12, S13, S15, S20, S22, S24, S26, S27 and S28. Recompute direct linear projections and centered scores with independent arithmetic at extraction, require max absolute disagreement <1e−8. Retain compact projections instead of a full frame cache. Check the training means, physical inputs, acoustic targets, offsets, masks, gates and strict bound independently. Stop as incomplete on failed integrity, inconsistent decisions or budget overrun. One pass, ≤1 GPU hour, ≤25 CPU minutes of analysis, ≤256 MiB new derived files. No tuning on these examples, field audio, external evaluation, or changes to earlier decisions.
