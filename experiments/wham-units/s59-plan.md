# Peleng · S59 · Does finer timing transfer to the structural test?

**27 December 2026 UTC · Locked before generation · Synthetic only**

[S58](https://github.com/abarsegov/whales2human/blob/d44781085bf85d0ad11f0df3536680b3402ff4d8/experiments/wham-units/s58-status.md) improved interval timing on ungrouped synthetic pulses. It left open whether that improvement helps distinguish two levels from continuous variation and whether a simple broadband detector would suffice. Apply the [S56 Fractional decision](https://github.com/abarsegov/whales2human/blob/a7b55b92b030374d6c051e6bdda90e350b7d966e/experiments/wham-units/s56-plan.md) unchanged to one new panel. Do not train a classifier, select another layer, use paired data for detection or estimate a temporal offset from earlier results.

## Design

Use PCG64 streams [26122759, draw, stream] for 24 independent synthetic draws, 0–23. Use draw 24 for engineering only. Reuse the [S56 schedule](https://github.com/abarsegov/whales2human/blob/31c4ff7e08998ebc652e79eaa764bd23012e76d5/experiments/wham-units/s56_source.py) exactly with the new seed namespace. Check complete schedule fingerprints against S56 and S57. Each scene has 14 spans of common duration within the scene, shared endpoints, an internal pulse per span, and optional incomplete edges. The first interval's fraction of the span is the manipulated variable.

- Binary has two levels with balanced randomly ordered signs and small independent jitter.
- PhaseBits has two levels with the same sign sequence as the fractional smooth Oscillator.
- Uniform varies continuously across strata. Oscillator is a smoothly saturated sinusoid with a random noninteger cycle count. OnGrid has an integer cycle count at the same starting phase.
- Permuted preserves Oscillator's multiset of actual ordered interval pairs and the full sign sequence, shuffling positions within signs. Shuffle permutes Binary intervals without preserving pairs.
- Ambiguous uses the shared trajectory with both a smooth and a permitted two-level explanation. Noise is colored background only with the energy of Binary before cropping.

Retain [S58 pulse families](https://github.com/abarsegov/whales2human/blob/866dc317854f24fe5fda3ce45aaeb3ca962b2ee6/experiments/wham-units/s58_source.py). Even draws use Short (129-sample taper, 2700 and 6800 Hz), odd draws Long (257 samples, 3200 and 6100 Hz). Use common ordinal shapes, receiver responses and backgrounds within a draw. Two receivers and two 10 s crops offset by 437.5 ms yield views A, B, E, F at 16 kHz. These are dependent views. Count only whole scenes. The families differ in several properties. Report their results separately without choosing one.

## One anonymous recording per decision

Each method uses the common 459-frame support. No known pulse count, boundary, offset, period, class, oscillator frequency, sensor label, other recording or condition goes into the detector. The assumption that adjacent intervals may sum to a regular span is specified in advance. Seal predictions before evaluating against the schedules.

1. **H0** uses the frozen block 10 WhAM projection, peak at least one unit above the track mean and 50 ms greedy suppression as in S58. **H1** keeps the peak list and uses the unchanged [three-point interpolation](https://github.com/abarsegov/whales2human/blob/866dc317854f24fe5fda3ce45aaeb3ca962b2ee6/experiments/wham-units/s58_predict.py). This is the primary paired comparison.
2. **E0** uses a broadband acoustic control, squared waveform samples weighted by a centered 513-sample Hann window, summed at the nearest native samples to each frame center (ties to even). No selected spectral carriers. Keep values ≥4 times their track mean, using the same 50 ms suppression. Assign the original frame times. **E1** refines those same peaks with the same interpolation.
3. **B** uses the identical broadband energy at every native sample from the first to last rounded center inclusive. Threshold at four times its own mean and apply the same suppression. Keep native sample times. No interpolation or WhAM detections enter this baseline.
4. **Exact** uses the native source times only after the lock. Its noise input is empty. It is a diagnostic after ideal detection, with one schedule per condition.

Energy windows use only samples inside the individual crop. Suppress neighbors at a distance ≤50 ms, highest values first and earliest index for ties. The S58 narrow spectral baseline failed on Long. Its outcome stands. The two new broadband comparisons are fixed before this study and are evaluated in full even if unfavorable.

## Locked decisions and stopping

Use the S56 Fractional rule with the registered pair-offset, gap, sign grid, correlation and flat abstention thresholds. Recovery requires a final call and labeled triple F1 ≥.85, all three timestamps within 35 ms inclusive. No call is required on each negative. The denominator is always 24 for each decision below.

- **Strict.** Both positives and five negatives (Uniform, Oscillator, OnGrid, Shuffle and Noise) must pass jointly on every view of the same draw. Require ≥20 scenes.
- **Safety.** Require no call on Ambiguous across all views of all 24 scenes. Report separately from strict.
- **Matched order.** Oscillator and Permuted must have period decisions and the former must exceed the latter's Fractional score by ≥.10 on every view of ≥20 scenes. Neither a negative call alone nor timing accuracy substitutes for this criterion.
- **Transfer.** Require H1 to pass all three gates and gain ≥3 net strict scenes over H0, with a one-sided exact binomial upper-tail p ≤.05 on strict discordances under equal marginal success (p=1 with no discordance). This is the sole inferential comparison. Show wins, losses, joint successes and failures, even on a stop. Compare E0, E1 and B descriptively. No superiority claim about WhAM from the H1 vs H0 comparison.
- **Timing.** Separately count complete scenes in each observed method. Every one of 32 signal-bearing tracks must have exactly the true number of events and each estimated time within 35 ms of the corresponding event. For complete scenes sum absolute errors of successive time differences, excluding noise. Report mean errors and the number of draws with at least 10% error reduction on H1 vs H0 (and E1 vs E0). Both arms must be complete with positive coarse error. Require ≥20/24 for the timing criterion. Report scenes free of noise-only peaks separately. Missing data cannot earn a timing pass.

Verify the paired sources, native clocks, no exact duplicates, frozen projections, independent broadband energy and peak lists, structural and timing arithmetic, discordances and seals. Stop on any failed integrity check or budget. Budget four engineering encoder inputs, 864 study inputs, one GPU hour, 45 CPU minutes for checking and analysis and 256 MiB including the archive and extracted copy. No substitutions, excluded scenes, tuning or alternate scoring after results. W2 and all previous stops including W v1.0 remain. No field or independent assessment inputs. A closed check through the coordinator is still required before field inference.
