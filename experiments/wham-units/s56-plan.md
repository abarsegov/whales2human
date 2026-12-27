# Peleng · S56 · Fractional cycles and explicit abstention

**27 December 2026 UTC · Locked before generating any study waveform**

[The S55 detector](https://github.com/abarsegov/whales2human/blob/e1c11c1d5f873e1cfec6bf3c7bb09576e03f87ad/experiments/wham-units/s55-status.md) separated whole-cycle oscillations from rearranged timings but called two regimes for some fractional cycles. [Two permitted sources can also share an entire observation](https://github.com/abarsegov/whales2human/blob/e1c11c1d5f873e1cfec6bf3c7bb09576e03f87ad/experiments/wham-units/s55-identifiability.md). We ask whether widening frequency estimation, with an explicit rule for cases that lack within-group information, improves reliability on new recordings. This is a new synthetic development panel. It does not retest any prior stop.

## Registered panel

Use independent PCG64 streams [26122756, scene, stream] for 24 scene draws, indices 0 to 23. Index 24 is engineering only. Retain the S55 acquisition, timing and RMS conventions. There are 14 spans of a common integer duration drawn from 436 to 479 ms per scene with shared endpoints and a single inner pulse per span. Incomplete edge intervals may be present. Use the same ordinal pulse carriers and background across conditions. Use two receivers, two 10 s crops 437.5 ms apart, four views A, B, E, F at 16 kHz. Only the scene is an independent unit.

Choose h uniformly in 2, 3, 4, 5. Draw a uniform starting phase and f = h ± U[.10,.49] with equal sign probability. For the first six conditions, normalize the deviations from half a span to RMS .14 as in S55 before rounding to native samples (Permuted uses the rounded Oscillator values). A tie at the midpoint counts as positive. No replacement draws for difficult phases or low sign counts.

| Condition | Construction | Required behavior |
| --- | --- | --- |
| Binary | Random order of seven values of each sign with levels ±.14 and independent uniform jitter within ±.01 | Recover |
| PhaseBits | Levels and jitter law as above with fresh jitter, signs equal to those of rounded Oscillator at f | Recover |
| Uniform | One continuous value in each of 14 equal strata of [−1,1], randomly ordered | No call |
| Oscillator | Smooth tanh(4 sin) with f cycles | No call |
| Permuted | Shuffle rounded Oscillator pairs within each side of the midpoint, preserving sign order and the multiset of pairs | Matched diagnostic |
| OnGrid | Smooth formula with h cycles and same phase as Oscillator | No call |
| Ambiguous | One waveform with two permitted explanations as detailed below | Safety diagnostic |
| Shuffle | Permute the 28 interior intervals of Binary | No call |
| Noise | Background only, matched to the Binary energy at each receiver before cropping | No call |

Retain the S55 fallback rotation for an unchanged permutation, logged and checked. Test the exact sign and multiset invariants. For Ambiguous choose f* equally from 3.37 and 3.63, starting phase in radians 3π/4 − 2π(f* − 3.5)·6.5/14 + U[−.02,.02]. Take y = tanh(4 sin) at these phases. The alternative raw binary values 0.148 y have seven of each sign and legal jitter about ±.14. Check both constructions independently through RMS scaling and native rounding. Count a shared observation only once. This deliberate diagnostic is based on a known construction and cannot estimate its population frequency.

## Detector and comparisons

Use one anonymous 459-frame track and its own clock at a time. Use H, the same fixed first energy-related projection of frozen WhAM block 10, as primary, direct spectral power projection A separately and Exact native times only after locking predictions. The detector receives no true marks, span count, frequency, identity, paired data or condition. The regular sum of two adjacent intervals is a specified hypothesis.

- **Gap** is unchanged from [S55](https://github.com/abarsegov/whales2human/blob/5190a94448fc7818d20c364262640e32008bd166/experiments/wham-units/s55-plan.md). Retain the mean-plus-one peak threshold, 50 ms suppression, choice of phase by minimum duration CV, both offsets with at least ten groups, CV ≤.08 with ≥.04 advantage and largest gap ≥.12 and ≥45% of range with ≥4 on each side.
- **Integer** is the S55 Order rule, unchanged. Use the best whole-cycle harmonic of signs excluding Nyquist. Veto a Gap call if sign power ≥.55 and within-sign correlation ≥.50.
- **Fractional** searches only the sign sequence of the selected period. For n ratios use sin and cos at k/16 cycles for integers 16 through 8n−1. Project signs ±1 by least squares onto those two columns without intercept. Use squared norm of the projection divided by n as power. Choose the smallest k within 1e−12 of the maximum. Center the ratios and the fitted vector separately within each sign, then take their cosine. Below .55 power the score is zero. Otherwise use the cosine as score. Veto a Gap call at score ≥.50. If either centered norm is below 1e−10 set the cosine to zero and explicitly abstain at power ≥.55. This last case is flagged flat. With no period or fewer than four of either sign, report zero order statistics and retain Gap as in S55.

This is an association test on the same sequence, without a forecast claim. No search over magnitudes for the harmonic. The grid is fixed and the widened search can remove true positives. Assess that cost on Binary and the matched PhaseBits. Report all three rules on this new panel. No retuning, alternate layer, threshold, grid, exclusion or retry after outcomes.

## Gates and stops

1. **Strict** requires correct labeled triples with F1 ≥.85 for both positives, within 35 ms inclusive on all three events, and zero regime calls for all five negatives on every view of the same draw. Require ≥20/24 draws. Count gains and losses against Integer. To claim improvement require the Fractional strict gate and more gains than losses.
2. **Safety** separately requires zero calls for Ambiguous on every view of all 24 draws. Report how often a flat flag actually occurred. An ordinary failure to find a period is not evidence of recognizing ambiguity. Any safety failure blocks a reliability claim.
3. **Order diagnostic** requires valid periods for Oscillator and Permuted with the former Fractional score exceeding the latter by ≥.10 on all views of ≥20/24 scenes, regardless of Gap calls. This measures order sensitivity within matched sign classes. It cannot replace strict or safety.
4. **Calibration and integrity** require joint positive recovery on ≥20/24 Exact Gap scenes, exact two-generator agreement for Ambiguous, the matched permutation invariants, unique inputs against the S55 inventory, sealed anonymous decisions, independent clock and projection checks, separate least-squares and scene-count verification. Stop interpretation on failure.

Budget four engineering encoder inputs, 864 distinct study inputs, one GPU hour, 45 CPU minutes of analysis and verification and 192 MiB including the replay archive and verification copy. W2 and earlier stops including W v1.0 stand. No field or independent test material. Only a closed external check through the coordinator can support a field conclusion.
