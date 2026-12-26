# Peleng · S27 · Two-level evidence without search and information lost at the codec

**26 December 2026 UTC · Prospective synthetic test. Lock before generating S27 inputs.**

[S26](s26-status.md) failed before thresholding for WhAM. Remove the demand to find three corresponding intervals and ask two simpler questions with no given change points. Can a single fixed whole-record statistic tell two levels from a matched spread in spectral contrast? Are there distinct waveforms that cannot be told apart using *any* deterministic function of the four code streams actually entering frozen WhAM?

## Paired sources and views

Use PCG64 SeedSequence([26122727, i, stream]), draws 0–23 with 24 reserved for engineering. Split 110 bins into consecutive sections of 60, 40 and 10 bins. The middle 40 are read by the W v1.1 clock. In order, using stream 0 within each draw:

1. In each section randomly permute equal numbers of −1 and +1 signs b. Draw independent uniform [−1,1] values. Subtract the mean separately within each sign and scale the resulting vector d to root mean square one over the section. Redraw only d until max |d| ≤ 1.9.
2. Render contrasts x(a) = (.9/√3) (b + a d) / √(1+a²) for **a = 0, 2⁻¹, 2⁻³, 2⁻⁷, 2⁻¹¹, 2⁻¹⁵, 2⁻¹⁹**. Call them binary, p1, p3, p7, p11, p15 and p19. The signs, mean zero and mean square .27 coincide exactly by construction up to numerical error. Each nonzero spread has continuous-valued deviations with the same signs throughout the ladder. There are no prescribed transitions for the detector. This tests discreteness of the mark values at emission times, not continuous dynamics between emissions or a repertoire of repeated trajectories.
3. Use the matched [S12](s12_source.py) pulse renderer, nuisance streams 1–3, gain and noise schedule, phases, jitter, orthogonal carriers, and a pulse-free noise control. The three views are original A, independent receiver error B and the A input cropped 7/16 s earlier E, always scoring the same 40 absolute bins. Match all nuisance draws across the contrast ladder and noise. Do not provide signs, change times or a selected interval to the readout.

## Exact input equality

Keep the frozen W v1.1 adapter, all codebooks in their released order, the first four streams as model input and block 10 as the only WhAM readout. Record the native and normalized FP32 input hashes, discrete codes (14 × 575), pooled H and D equality hashes and continuous readouts. Use identical batch sizes. Confirm the instrumented operation against the pinned original embedding and encoder outputs on the reserved pair. Require repeatable encodes. Verify all 576 study inputs distinct both as pressure and after FP32 conversion. Check against previous native synthetic input manifests S12, S13, S15, S20, S22, S24 and S26. A collision before the codec would invalidate the example. Require agreement of the middle pressure interval under the crop shift.

For each nonzero a versus binary within the same draw and view, count differing code positions among the first 4 × 575 and all 14 × 575. Equality is literal array equality without tolerance. Require matching pooled WhAM and codec readouts whenever the first four streams agree. Report per-view equalities, simultaneous equality across all three views and joint counts with at least one equality. Separate cases in which later code streams still differ from cases of full equality. Report median relative L2 change in FP32 input and median changed model-input codes by view. Noise versus binary is a negative control.

One verified collision suffices as an existence counterexample for exact discrimination by a deterministic readout for that input. For a given spread, if k draws have a collision in any view, at most 24−k draws could have both records classified correctly in **every** view by a record-only deterministic function of the four streams. This bound does not cover fusion of different views. Report the separate all-view collision count for fusion. No interpolation, universal resolution limit or population error claim.

## Whole-record test

With the [S22 directions](s22_fit.py) fixed at archive SHA-256 `30e7dffe58be411cbfaf49641f3c06268827e58d37d741563c2b53b2225191ff`, use paired projection H of WhAM block 10 as primary, mismatched control HR, paired codec direction D and direct spectral contrast P. These scalar readouts and bands are fixed. Fit nothing. On each track of 40 bins subtract its temporal mean, giving y. Define S = mean(|y|) / √mean(y²), or zero for RMS ≤ 1e−12. S equals one for balanced equal-magnitude levels. It need not be small on other processes. The noiseless signed ladder itself has S = 1/√(1+a²).

* **Paired sensitivity** at each spread requires S(binary) > S(spread) + 1e−10 for the same draw in all views on ≥20/24 draws. Count opposite rankings and ties separately by view. A paired ranking alone does not support classification of a single record.
* **Standalone screen.** Declare two-level-like if S ≥ .97. Require ≥20/24 binary declarations jointly across A, B and E, ≤3/24 noise declarations per view, ≤3/24 p1 declarations per view, and ≥20/24 draws with joint binary declaration and joint p1 rejection. The primary contrast p1 is the only broad-spread test. For each smaller spread report the same gate with that spread replacing p1. This threshold deliberately describes a tolerance. The analytic clean statistic already predicts that narrow alternatives can pass. No threshold search or exact-state claim.
* Report these outcomes separately per readout. The direct measurement and frozen codec comparisons cannot rescue H. Do not score planted change times. A passing screen would establish only discrimination for the tested sources.

## Verification and stop

One pass with six engineering encodes (two instrumented pairs and one original pair), 576 study inputs, ≤1 GPU hour, ≤20 CPU minutes for analysis and independent checks, ≤512 MiB derived files. Verify middle-window identities, per-section signs and first two moments to 1e−12, unique continuous values in each middle window, matched relative per-bin energy error <1e−10 and code dimensions and ranges. Check archive hashes, replay statistics and collision counts independently, and retain a compact synthetic reproduction package with no audio or weights. Stop as incomplete on a failed invariant, numerical disagreement or overrun. No new layers, source choices or fitting to these observations. All earlier stops stand. No natural recordings or external assessment materials.
