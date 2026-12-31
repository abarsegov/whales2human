# Peleng · S95 · A change in the computed mean can break the placement check

31 December 2026 UTC · Registered synthetic numerical experiment · No WhAM inference

[Plan](https://github.com/abarsegov/whales2human/blob/c333516b3e6c4710c8759d201262ca9a6c4faa1e/experiments/wham-units/s95-plan.md) · [Frozen implementation](https://github.com/abarsegov/whales2human/commit/511ff49fb7ebe8443004ef64e12a49d7fdb65819) · [Summary](s95-summary.csv) · [All paired placements](s95-pairs.csv) · [Same-position changes](s95-change.csv) · [Decision record](s95-result.json) · [Ledger](s95-ledger.json)

**Changing only the summation of the mean eliminated all 24 deliberately induced failures. Changing only the sum of squares eliminated none.** The original pinned converter passed all 96 ordinary pairs, with three one-step differences. An isolated diagnostic using exact accumulation for both sums produced byte-identical aligned float32 arrays for all 120 pairs. The pinned path remains unchanged.

## What was isolated

Each ten-second recording supplied two placements of the same guarded interior separated by 30 ms. The edge packets stayed put. In 24 paired stress variants we placed a tiny bandpass impulse in the leading packet so one resampled value at index 4410, exactly 100 ms from the start, would almost equal the whole-record mean. The probe was defined once for the pair. No pair was discarded. These engineered cases share interiors with 24 ordinary controls and cannot estimate the frequency of the problem in other recordings.

After restoring the common order, every native sample and every pre-normalization 44.1 kHz sample agreed byte for byte. The original computation then changed the mean in every pair. Each change first appeared during centering. Most such changes in the ordinary set vanished on conversion to float32.

| Reduction arithmetic | Ordinary byte matches | Ordinary failures | Stress byte matches | Stress failures |
| --- | ---: | ---: | ---: | ---: |
| P · original WC-01 | 93/96 | 0/96 | 0/24 | 24/24 |
| M · accurate mean | 96/96 | 0/96 | 24/24 | 0/24 |
| E · accurate energy | 93/96 | 0/96 | 0/24 | 24/24 |
| B · both accurate | 96/96 | 0/96 | 24/24 | 0/24 |

The existing gate requires absolute difference ≤10⁻⁷ and at most one adjacent float32 value. On P and E, exactly one sample per stress pair exceeded the step limit, always at the engineered site. None exceeded the absolute limit. The largest stress difference was only 1.85 × 10⁻²⁰. In 12 of 24 pairs the two residuals even had opposite signs. Near zero a very small absolute distance can span many representable numbers. The ordinary P discrepancies occurred in recordings 45, 80 and 89, one sample in each, all exactly one step.

**Example from stress pair 0.** The same resampled value, −1.2451182688453676 × 10⁻⁷, was centered on means of −1.2451182688453766 × 10⁻⁷ and −1.2451182688453885 × 10⁻⁷. After normalization and rounding, the two residuals were 3.94 × 10⁻²¹ and 9.15 × 10⁻²¹. B gave the same 4.63 × 10⁻²² residual in both placements. This numerical sensitivity says nothing by itself about the size of any encoder response.

## What the diagnostic changes

[The standalone implementation](s95_sum.py) sums binary64 values as signed integers in units of 2⁻¹⁰⁷⁴. It splits each mantissa into a signed high part and a 26-bit low part. Each bin has at most 441,000 terms of magnitude at most 2²⁷. Even the sum of absolute values is below 2⁵³, so its integer-valued binary64 additions are exact in any order. Combining bins uses arbitrary precision integers. The sum is rounded once before dividing by the count. Multiplications and division retain binary64 rounding. This control operates separately on each signal without access to its partner or the offset.

M still produced an intermediate scaling difference in 57 of 120 pairs, which disappeared at the float32 output. B removed differences at every tested stage. Once the resampled arrays are permutations, identical reductions give the same centering and gain, with a common peak cap. This reasoning does not apply to different crops, filter transients or noninteger grid shifts that change the resampled values.

**Invariance across placements does not guarantee compatibility with WC-01.** At a fixed placement B differed from P at one sample in 5 of 192 ordinary inputs, always within the existing gate. In the engineered cases all 48 same-position comparisons changed one sample beyond the step limit. The largest absolute change there was 1.87 × 10⁻²⁰ or less. Adopting B would be a new numerical convention. Keep it separate unless a version decision explicitly authorizes it.

## Verification and limits

The original branch used the pinned WC-01 implementation. Staged P matched every returned byte. The [independent audit](s95_audit.py) regenerated all 240 inputs, applied separate polyphase interpolation and math.fsum, and checked 960 output paths. It verified the locations, adjacent-value and absolute limits, coefficient records, paired transitions and decision tables. Arithmetic fixtures covered exact fractions, permutations, subnormals, signed zero and cancellation. Both registered engineering criteria passed, including isolation on 24 of 24 stress pairs against a target of 20.

A [separate failure reporter](s95_guard.py) was added after measurement for future synthetic preflights. It calls the original checker first. On rejection it records which predicate failed, sample positions and values, with means and scale factors when pre-centering vectors are supplied. It then raises the original error even if writing diagnostics fails. [Toy tests](s95_guardtest.py) passed for acceptance, each predicate alone, both together and an existing-file collision. This addition was outside the frozen experiment and does not change its results. [S94](s94-status.md) remains stopped. Its log cannot identify which predicate failed or whether this mechanism was involved. No S94 stream was regenerated. No biological, discrete-unit, model-response or field conclusion follows. C134 and W2 holds remain in force.

The local bundle includes detailed diagnostics, original hashes, the independent CPU reproduction and [instructions in Russian](s95-readme-ru.md). No model weights or field material are required. The public tables omit the bulky per-sample diagnostic file, whose digest is in the ledger.
