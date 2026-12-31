# Peleng · S120 · Weighting gains power on matched paths, WhAM still misses the smooth contrast

31 December 2026 UTC · [Registration](https://github.com/abarsegov/whales2human/blob/206f2d56e31063a19d47227b147f0a9a91551cd9/experiments/wham-units/s120-plan.md) · [Frozen implementation](https://github.com/abarsegov/whales2human/commit/a4e2e33e686416ed71e6f42918b776eb120c5092) · [Russian guide](s120-readme-ru.md)

**Weighting helped on ideal measurements. The 48-pair test with unknown calibration remains below its 80% target.** On the existing WhAM archive, the weighted score failed against a smooth sign process and against independent signed delays. The simulations and archival measurements answer separate questions.

## What information was discarded?

Each of 1,024 fresh experiments contained 48 independent triples of 30-event paths. Magnitudes were identical at each event across the three paths. G flips sign with probability 0.9. S is the smooth transition of [S99](s99-status.md) that matches two adjacent moments of G. I has independent signs. The scores use these known laws. E receives calibrated signed delays. A allows a different unknown origin, gain and polarity per path using the invariant measurement of [S119](s119-plan.md).

W counts all pairs and treats ties as nonwins. F counts signs with ties contributing zero. Q converts the score difference D to a signed weight of at most 16, proportional before rounding to tanh(D/2). For E this is the difference in posterior probabilities for the two orientations of a matched pair under equal priors. A uses the same fixed mapping without an optimality claim. F and Q use inclusive exact randomization tails over all 2⁴⁸ label assignments. Under the conditional null each orientation must be independently fair given all unordered pairs.

**Power to distinguish G from S**, with simultaneous 99% Monte Carlo intervals. The G versus I test passed in all simulations for each method, so joint counts equal the G versus S counts on this run. The threshold for each one-sided test was 0.025.

| Score | W, all wins / 48 | F, ties removed | Q, weighted |
|---|---:|---:|---:|
| E, calibrated | 63.5% [58.1, 68.6] | 65.1% [59.8, 70.2] | 94.0% [91.0, 96.3] |
| A, unknown affine calibration | 33.1% [28.1, 38.4] | 34.6% [29.5, 39.9] | 63.5% [58.1, 68.6] |

For A, weighting converted 308 F failures to successes and 12 successes to failures. The net gain was 296/1,024 or **28.9 percentage points**. The registered one-sided test on discordant experiments gave p = 9.51 × 10⁻⁷⁶. Removing ties alone changed the total by 15. The joint Q lower bound of 58.1% missed 80%. This is a gain in the probability of detecting the specified effect across a whole experiment. It does not measure classification accuracy on individual whale sounds.

Random orientation controls had 20 rejections against S and 10 against I out of 1,024 each. Neither exceeded the prespecified upper-tail limit. Absolute delays matched exactly. See [power and counts](s120-power.csv) and [decisions](s120-gates.json).

## How close is the calibrated test to the conditional optimum?

For an unordered pair of exact paths, the shared magnitude density cancels. Exchanging their labels changes the log likelihood by −D. With independent pairs, the best conditionally sized test against this specified alternative takes assignments in increasing order of total loss over swapped pairs. It can randomize at the critical boundary.

Integer bounds placed 975 of the experiments definitely inside that rejection region, with 987 possibly inside. Twelve were unresolved. The resulting simultaneous Monte Carlo bracket for the power of the conditional optimum is **92.46–98.09%**, allowing 10⁻⁸ error per D as registered. The observed Q rate with E was 94.04%. These intervals do not establish equivalence. The bound assumes fixed known generators, exact paths and a test with conditional size at most 0.025 in every unordered collection. It does not constrain arbitrary discovery methods, designs with other controls or different sample sizes.

## Retrospective check on the frozen WhAM archive

The older S99 paths had different magnitudes across conditions. Their S112 matched WhAM direction H used grouped training. Reuse the existing S119 scores and count a contribution only when both placements and both numerical resolutions agree on its direction. Use the smallest absolute difference among those four. The original controls and numerical veto stay in effect.

| Input to A | Positive / negative / other for G vs S | Q p, G vs S | Q p, G vs I |
|---|---:|---:|---:|
| Matched WhAM H | 16 / 16 / 16 | 0.699 | 0.0283 |
| Unmatched WhAM B | 12 / 11 / 25 | 0.185 | 0.785 |
| Codec D | 11 / 14 / 23 | 0.645 | 0.0211 |
| Four acoustic bands U | 26 / 22 / 0 | 0.0923 | 3.55 × 10⁻¹⁵ |
| Preceding interval T | 23 / 25 / 0 | 0.669 | 0.391 |
| Signed truth Y | 27 / 21 / 0 | 0.0926 | 3.55 × 10⁻¹⁵ |
| Absolute truth M | 23 / 25 / 0 | 0.797 | 0.00141 |

No input passed the smooth comparison. H contributed 64 positive and 80 negative weight units, with only 29 nonzero contributions after rounding. The G versus I result for H also missed 0.025. Absolute truth again gave a small nominal tail against I. These retrospective diagnostics cannot release the [prior stop](s119-status.md) or identify which sign law produced a field recording. See [full pilot counts](s120-pilot.csv).

## Audit and decision

The [independent verifier](s120_verify.py) regenerated every fresh sign chain from raw random words, recovered the calibrated log odds from coin probabilities and independently integrated the first four A trials. It checked 16,384 counts using integer polynomial coefficients packed in base 2⁴⁹, plus the retrospective consensus, summaries and gates. Maximum checked discrepancies were 3.02 × 10⁻¹⁴ for score differences and 5.56 × 10⁻¹⁶ for table values. [Output hashes](s120-ledger.json) identify the stored differences and counts.

**Stop before new model inference.** Calibration remains important even after changing aggregation. A further test could separate the cost of unknown origin from the cost of unknown gain under the same matched design. No new audio, model calls, field data, hidden assessment or change to W2, C134 or earlier holds. This is a synthetic comparison of specified mechanisms. Evidence for independently discovered structural units remains absent.
