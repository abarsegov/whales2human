# Peleng · S117 · Two common cuts leave residual order in the synthetic WhAM projection

31 December 2026 UTC · [Registered plan](https://github.com/abarsegov/whales2human/blob/d562f43d6154e90ce90cccc6405eac4e4172b407/experiments/wham-units/s117-plan.md) · [Frozen code](https://github.com/abarsegov/whales2human/commit/7943fb393f505231d8ebfff7d3f7930233d59538) · [Russian guide](s117-readme-ru.md)

**The matched WhAM projection rejects the specified common three-level explanation on this development sample.** All 258,841 assignments with up to two cuts retained a negative aggregate ordering of the score with synthetic delay magnitude at both window placements. The largest exact conditional p value was 0.000003222, below 0.0125. The calculation uses the known synthetic input to audit a fixed readout. It cannot identify units in sperm whale recordings or decide whether a response is continuous.

## What was ruled out

Suppose the entire influence of absolute delay on scores and eligibility came through at most three contiguous intervals. Allow arbitrary common cut locations, sign effects, recording differences and other nuisance. The specific null requires that reassigning magnitudes within any one recording, sign and interval leaves all scores and eligibility unchanged. The two thresholds must work for both signs and all recordings.

This excludes a narrow way of explaining the observed dependence. A changing response within a discrete class, other cut positions for different animals or recording conditions, finer quantization, a smooth acoustic effect and a nuisance that depends on delay remain possible. A detectable residual does not tell us how many biological units exist. The direction of the fixed projection is arbitrary.

## Why this result differs from S116

[S116](s116-status.md) required order in every fixed third. It found little in the lowest third. Here both hypothetical cuts can be placed anywhere, including together in the upper range. For each assignment we accumulate evidence inside its intervals. Strong variation in some intervals can outweigh weak variation elsewhere. We require the aggregate result to survive **every** assignment and both placements. We do not claim order within each interval separately. The statistic and rejection rule changed prospectively for this follow-up. S116 remains unchanged.

The inputs were [S112](s112-status.md) scores on draws 12–23 of the [S99](s99-plan.md) independent uniform condition. Those 24 synthetic recordings each contained 30 automatically detected events. The two placements were the same waveform shifted by 30 ms. The matched H direction came from frozen WhAM block 10 with extra information about matched synthetic versions during training. The synthetic delays entered only evaluation. Prior results on this archive informed the question, so the probabilities are fixed-design diagnostics on known data. No fresh external confirmation is claimed.

## The strongest challenge to the result

Sorting the 720 distinct magnitudes gives 719 interior gaps. We tested the uncut case, all 719 single cuts and all 258,121 distinct pairs of cuts. Empty intervals reduce to cases with fewer cuts. The following rows give the least evidence against the null at each cut count.

| Cuts | Placement | Cut positions in sorted events | Positive votes | Negative votes | Largest p |
|---:|---:|---|---:|---:|---:|
| 0 | 0 ms | None | 118 | 526 | 2.28 × 10⁻⁶² |
| 0 | 30 ms | None | 133 | 500 | 6.36 × 10⁻⁵¹ |
| 1 | 0 ms | 368 | 169 | 409 | 6.07 × 10⁻²⁴ |
| 1 | 30 ms | 428 | 186 | 385 | 5.68 × 10⁻¹⁷ |
| 2 | 0 ms | 367, 535 | 194 | 340 | 2.73 × 10⁻¹⁰ |
| 2 | 30 ms | 256, 524 | 203 | 309 | 3.22 × 10⁻⁶ |

The hardest assignment put 256, 268 and 196 events into the three intervals. Its indices are witnesses to the maximum p value. They have no standing as estimated physical boundaries.

## Controls and precision

| Projection or fixture | Assignments clearing the p and direction checks at both placements | Largest p | Reject the common cuts? |
|---|---:|---:|---|
| H · WhAM with matched training | 258,841 | 0.00000322 | Yes |
| B · WhAM without matching | 2,575 | 1 | No |
| D · Codec | 227,068 | 0.7602 | No |
| T · Preceding interval | 8 | 1 | No |
| M · True magnitude | 258,841 | 4.04 × 10⁻¹⁷⁴ | Yes |
| K · Three planted levels | 247,576 | 1 | No |
| V · Four planted levels | 258,801 | 0.02148 | No |

Even though the three-level control cleared the comparison in 247,576 assignments, 11,265 possible assignments remained. Searching for any successful rejection would have been misleading. The four-level control retained 40 assignments, illustrating limited sensitivity to some finer staircases. The controls do not establish a general advantage of WhAM over the codec. Assignment counts overlap heavily and have no interpretation as independent trials.

## Why the probability calculation works

For a given placement and assignment, split observations by recording, sign and interval. In each cell insert events in increasing magnitude order. At each insertion, a score above more prior scores than it is below receives a positive vote. A negative vote is the reverse. An equal split abstains. Use chronological slot to break exact score ties before insertion. H had no tied within-recording, same-sign score pairs. The tied controls use the same fixed tie rule.

Under a true fixed partition, conditional on cell memberships, unordered magnitudes, fixed scores, nuisance and slots, the independent uniform generator and sharp invariance imply uniform permutations of magnitudes within cells. The score order can be fixed even when scores tie. A uniform permutation has independent insertion ranks because the sequence of ranks uniquely specifies that permutation. At insertion j each rank from 1 to j is equally likely. Given the positions of abstentions the remaining signs are fair independent coins. This yields an exact two-sided binomial tail without treating all event pairs as independent.

The least favorable p value over assignments and placements is conservative under this composite null. Any true fixed partition induces one included assignment, so rejecting every assignment requires rejecting that one as well. There is no assumption of independence between the two windows or between the assignments. Exact integer arithmetic with common denominator 2⁷²⁰ was used for the comparisons.

## Verification

The [examples](s117_examples.py) enumerated all permutations through seven events, including ties, and compared a mixed-cell fixture against direct enumeration. The [independent audit](s117_verify.py) regenerated paths and eligibility, inserted scores in local sorted lists, accumulated rectangular contributions to interval counts and used Pascal recurrence for probability numerators. It matched all 7,247,548 stored counts, all 42 maximum witnesses and every decision. An independent binomial CDF check also passed. No new model calls or field observations. Earlier stops, W2 and C134 remain.

[Summary by placement and cut count](s117-summary.csv) · [Decisions](s117-gates.json) · [Checksums](s117-ledger.json). The local replay archive includes both vote counts for every condition, placement and assignment.
