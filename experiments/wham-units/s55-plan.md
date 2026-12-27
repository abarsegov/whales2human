# Peleng · S55 · Does order within a timing class reveal a smooth oscillator?

**27 December 2026 UTC · New synthetic panel · Locked before generation**

[The S54 timing rule](https://github.com/abarsegov/whales2human/blob/53f5bc35af1eb162ac0e161e2b76c9bfc84c5f00/experiments/wham-units/s54-status.md) recovered planted two-level ratios in unmarked recordings, but also declared two regimes for a smoothly saturating oscillator, even with exact event times. S55 tests a candidate safeguard and the information it uses. Oscillating short/long choices alone are a poor reason to discard a discrete explanation because a discrete control can have exactly the same sequence of choices. We ask whether the *positions within each side* carry additional evidence of smooth phase progression.

## Design

Generate 24 fresh independent scenes, indices 0–23, with PCG64 namespace [26122755, scene, stream]. Index 24 is for engineering. Retain S54's two receivers, four views A, B, E, F, 16 kHz sampling, colored backgrounds, normalized impulses, ordinal carrier matching, 10-second crops, sensor response and 459 frame clocks. In each scene use 14 spans of **one common duration** drawn as an integer from 436 through 479 ms. Constant duration permits exact matching of native interval multisets across permutations. This differs from S54's jittered durations and limits comparison between studies. Each span has one internal impulse at the indicated fraction and shares its endpoints with neighboring spans. Draw optional incomplete intervals on the two ends and a common start as in S54. Add no separators. All signal conditions use the same pulse shapes by ordinal index, sensors and backgrounds in the scene. The noise-only condition has the energy of Binary for each sensor before cropping.

Let j run from 0 to 13. Choose h uniformly from 2, 3, 4, 5 cycles and a uniform starting phase φ. Set v(j) = sin(2π h j / 14 + φ). The first interval occupies fraction .5 + u(j), rounded to the nearest native sample (even ties). Scale u to RMS .14 before rounding in the first four conditions and OffGrid.

| Condition | Timing construction | Scored target |
| --- | --- | --- |
| Binary | Seven of each sign in random order. Start from ±.14 plus independent uniform jitter within ±.01. | Recover both classes |
| PhaseBits | Same jitter law with new draws, signs equal to those of v. A discrete oscillator. | Recover both classes |
| Uniform | Continuous draw in each of 14 equal strata of [−1,1], in random order | Reject |
| Oscillator | Smooth tanh(4 v) | Reject |
| Permuted | Within each side of .5 independently permute the actual rounded Oscillator positions | Diagnostic only |
| OffGrid | Same smooth formula with h changed by +.37 or −.37 cycles, chosen equiprobably, phase unchanged | Reject |
| Shuffle | Permute the 28 interior Binary intervals | Reject |
| Noise | Colored receiver background only | Reject |

For an entirely unchanged permutation, rotate one nonconstant class by one position (Shuffle uses the whole list). Log any such fallback. Require Oscillator and Permuted to differ while sharing **exactly** the sign at each span, all span boundaries and the multiset of ordered native interval pairs. PhaseBits shares these sign choices but has independent within-class positions. A sign in this design is determined by the side of the midpoint. An exact midpoint counts as positive. Use the same convention for PhaseBits if rounding makes an exact midpoint. Test these identities before scoring and independently after the lock.

## Blind detector

Run separately on one anonymous 459-frame track and its own clock. H, the fixed unlabeled first axis of frozen WhAM block 10 used in S54, is primary. A, the corresponding direct spectral projection, is the acoustic comparison. No event labels, boundaries, paired identities, condition, number of spans, frequency or other recording enters prediction. Reuse the S54 timing detector and whole-record crop conventions. Exact times are reserved for a separate diagnostic after predicted rows are sealed.

1. **Gap.** Keep frames at least one unit above the row mean, greedily suppressing neighbors within 50 ms inclusive in descending value order (earlier ties). Try both starting offsets of successive two-interval groups, retaining complete triples. Require at least ten groups in each offset. Choose the lower population CV of durations (earlier offset on ties). Require CV ≤.08 and an advantage ≥.04. For the chosen phase report r, the first interval divided by total duration. Gap calls two regimes if the largest sorted gap is ≥.12 and ≥45% of the range with ≥4 examples on each side. Use the earliest largest gap and stable ranks. The low class is 0. Do not supply training templates.
2. **Signs.** For the chosen period, let s = +1 at r ≥.5 and −1 otherwise. If no period was found or either sign has fewer than four examples, set all order statistics to zero. Otherwise consider all integer harmonics k = 1 through floor((n−1)/2) in n observed groups. Compute a and b as the dot products of s with cos(2π k j / n) and sin(2π k j / n). Select the smallest k within 1e−12 of the maximum power P = 2(a²+b²)/n². Signs retains a Gap call only for P < .55.
3. **Order.** For the same frequency set z = a cos + b sin. Subtract each sign's own mean separately from r and z. Let ρ be the cosine between these two centered sequences, or zero if either L2 norm is below 1e−10. Use score ρ if P ≥.55 and zero otherwise. Order retains a Gap call only for score < .50. Both alternatives can veto a call. They never add a new group, move an endpoint or relabel a class. This is an offline diagnostic of conditional association. Magnitudes are used in the phase search and in Gap. There is no forecast of withheld future intervals.

The frequency scan is fixed, uses signs alone and excludes Nyquist. No fitting of cutoffs, templates, additional bands, alternative phase indices, layer choices or exclusions after seeing outcomes.

## Decisions and stopping

Use the S54 one-to-one match within 35 ms inclusive on all three impulses and require labeled F1 ≥.85 per positive view. Both positive controls must be recovered. Every negative condition must have zero regime calls. Require all four views on the same draw. Count 24 independent scenes per decision. Require ≥20 successful scenes for each affirmative decision.

- **Primary strict test** requires Order to meet all seven scored conditions together. Report equivalent Gap and Signs results and scenes gained and lost against Gap. Separate the on-grid and off-grid failures. Permuted is excluded from strict outcomes because its generative interpretation is ambiguous.
- **Order-specific diagnostic** requires the Oscillator score to exceed the matched Permuted score by ≥.10, with valid period calls in both on every view of the same scene. Evaluate regardless of the largest gap. A failure blocks a positive claim of robust sensitivity to order beyond the matched sign and position distributions. Report exact-time results separately, never substitute them for H.
- **Calibration.** Gap must pass both positive conditions jointly on exact times in ≥20 scenes. A failure stops mechanistic interpretation. Require matched native pairs, sealed predictions, independent timing, projection, order and decision checks. Distinguish success on this restricted interval-pair hypothesis from discovery of spontaneous discrete units. Stopped S54 and W v1.0 decisions remain stopped.

Budget four engineering examples and 768 distinct study inputs, one GPU hour, 30 CPU minutes of analysis and verification and 192 MiB of new files including the archive and extracted verification copy. Stop on integrity or budget failure. Check the input inventory through S54. No field data, assessment inputs or keys. W2 and all earlier stops remain. Independent closed validation through the coordinator would be required before field inference.
