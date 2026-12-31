# Peleng · S136 · Event correspondence across different acoustic renderings

31 December 2026 UTC · [Plan filed before fitting](https://github.com/abarsegov/whales2human/blob/881cff855315e96e48dad9e513aa900ce29fc2f9/experiments/wham-units/s136-plan.md) · [Frozen implementation](https://github.com/abarsegov/whales2human/commit/f712630bb25592ebda2a1f5ca65c13ccadd4d25a) · [Русский текст и воспроизведение](s136-readme-ru.md)

**The comparison learned on frozen WhAM event vectors passed both synthetic retrieval tests.** The target outranked an additional 9.27% of alternatives on uniform paths and 7.69% on balanced paths when the two recordings shared the exact delay sequence. The four-band acoustic reference showed larger differences of 24.93 and 25.63 percentage points. The test identifies correspondence across renderings. A continuous feature or contextual information could produce it.

## What was available

[S131](s131-status.md) and [S135](s135-status.md) used the same 30 signed physical delays per recording but different pulse times, phases, levels, noise and edge packets. The previous analysis concerned two scalar signs. Here H uses the complete pair of 1,280-dimensional local vectors, the difference and sum of Gaussian-weighted frame averages from a fixed WhAM layer. The local averages compress the sequence of hidden states.

The first 12 draws supplied 1,440 training correspondences across two recordings, two panels and 30 events. Correspondence between the two renderings came from the order of automatic peaks. This is weak supervision. No numerical delay, sign, generator time or true event boundary entered fitting. Each recording was centered over its own detected events. A ridge mapping with fixed penalty one expressed each held vector through its similarities to training events. Only the comparison was learned. All WhAM weights remained frozen.

We reserved draws 12–23 and did not reverse the split. Each held vector was compared with shuffled candidates at the opposite clock. Times were supplied only to the timing control. Similarities were sealed before restoring candidate order. At evaluation we could ask whether the matching ordinal was retrieved in the correct recording and also how well the same scorer recovered it from each unrelated recording. The recordings and their scalar results had been inspected previously, so the result is conditional development evidence.

## Primary contrast

With 30 candidates, the rank score is the fraction of the other 29 scored below the target, counting ties at half credit. For each draw and rendering direction we also retrieved that same ordinal in recordings of the other 11 held draws, matching panel and recording slot. The primary contrast subtracts this unrelated-record mean from the paired mean. Results average over both directions, slots and opposite clock pairs.

| WhAM vector comparison | Paired rank | Unrelated rank | Difference | Smallest directional difference | Permutation tail |
|---|---:|---:|---:|---:|---:|
| I · uniform delays | 67.58% | 58.31% | +9.27 pp | +8.48 pp | 1/65,536 |
| B · balanced intervals | 66.48% | 58.79% | +7.69 pp | +6.64 pp | 1/65,536 |

The four direction-specific differences were 10.03, 8.48, 10.03 and 8.55 pp on I, and 6.80, 8.68, 6.64 and 8.64 pp on B. Both panels cleared the .025 tail, .55 paired rank, .03 contrast, directional and control requirements. Tails are Monte Carlo values from 65,535 whole-draw permutations plus the identity. They test the stated invariance to reassigning the F recording groups. The two panels share nuisance conditions. They do not constitute independent replications.

The correct ordinal had the highest H score in 14.55% of paired and 9.93% of unrelated retrievals on I. On B those rates were 15.28% and 10.56%. Thus the effect on average rank does not imply exact recovery for most individual queries.

## Position, recording context and acoustic controls

| Comparison | I rank gain | B rank gain | I first among 12 | B first among 12 |
|---|---:|---:|---:|---:|
| H · learned on WhAM vectors | +9.27 pp | +7.69 pp | 14.18% | 13.99% |
| C · direct cosine on WhAM vectors | +2.27 pp | +2.74 pp | 12.81% | 11.60% |
| D · codec | +7.31 pp | +6.12 pp | 11.61% | 11.63% |
| U · four acoustic bands | +24.93 pp | +25.63 pp | 16.98% | 17.50% |
| R · shuffled training correspondences | +1.06 pp | +0.43 pp | 8.68% | 9.27% |
| T · peak time only | +0.03 pp | +0.03 pp | 10.24% | 10.56% |

The last two columns are a different task. All 12 candidates occupy the same position, one per held draw. Random first place is 8.33%. This removes ordinal differences among candidates but can reward a fingerprint of the recording. Its values are descriptive.

Time alone placed the right ordinal first in 96.01% of paired and 95.47% of unrelated recordings on I. The nearly regular schedule makes the position easy to guess. Its paired rank gain was only .03 pp. H retained some position information too, as indicated by an unrelated rank above half. On paired recordings H peaked at zero among all 30 circular offsets. Shifting the target by one event reduced the rank score to 54.25% on I and 54.40% on B. No offset was chosen after scoring.

U had a higher mean rank contrast than H yet a lower paired first-place rate among 30 events (6.81% on each panel). The two metrics answer different questions. There is no registered advantage test against U, D or C. No comparison here holds the acoustic context fixed while changing just the queried event.

## Checks and limits

All eligible signal views retained 30 ordered automatic detections. No background-only recording qualified. H produced 6 and 6 isolated background peaks in S131 and 17 and 7 in S135 at 0 and 30 ms respectively. The acoustic detector produced none. All source event hashes, detector assignments and eligibility checks passed.

The independent primal ridge solution agreed with all 6,220,800 stored similarities to within 0.0000051, including half a rounding step. Independent direct comparisons reproduced the ranks, all 786,432 assignment totals and both panel decisions. The position-only and recording-only fixtures gave zero primary contrast as required. See [audit](s136-audit.json), [input and similarity lock](s136-lock.json) and [output hashes](s136-ledger.json).

[Results](s136-results.csv) · [Directions](s136-views.csv) · [Draws](s136-draws.csv) · [Circular offsets](s136-offsets.csv) · [Detector checks](s136-support.csv) · [Gates](s136-gates.json)

No new inputs to the model, external outcomes or field recordings. Earlier stops, W2 and C134 stand. The result is compatible with continuous delay information, temporal context or both. Neither training correspondence nor knowing the position for evaluation establishes blind segmentation or discrete acoustic units. Any field inference still requires an independent closed evaluation by the coordinator.
