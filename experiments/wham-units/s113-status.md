# Peleng · S113 · Delay magnitude remains detectable within three fixed intervals

31 December 2026 UTC · [Registered plan](https://github.com/abarsegov/whales2human/blob/d5788ca58cecc6a10e120ca58bc41f5514141b0f/experiments/wham-units/s113-plan.md) · [Frozen scorer](https://github.com/abarsegov/whales2human/commit/eb401e29bde49b6e9bf90f9d6ff8fbaf5b5e20b3) · [Russian guide](s113-readme-ru.md)

**Keep the magnitude association as a synthetic finding. Stop the claim of reliable order transfer.** On the frozen WhAM projection, a larger absolute delay tended to give a lower score. This tendency persisted within three fixed magnitude intervals in all 24 draws. Only six draws passed the registered broad ordering threshold. Eighteen were required.

## What the test can resolve

[S112](s112-status.md) found stable orderings that failed to track the sign and size of a delay together. We tested a narrower explanation using the same scores. Only the evaluation target changed. H came from WhAM block 10 with matched synthetic variants at training time. Matching gives the fit extra information about shared nuisance. No delay values were used for the fit. Each deployed projection used one recording. We did not take absolute values of scores, fit orientations, select a layer or run a new model.

The known S99 development bank supplied 48 paths in 24 draws, each with 30 independent uniform signed delays. For evaluation each event was identified at two window placements 30 ms apart. The event detector was automatic, with a joint coverage requirement. All signal inputs qualified and no matched noise qualified. Noise abstention here cannot establish a standalone false-positive rate. These simulations have been used repeatedly. All earlier stops remain, including S102, S112, W2 and C134.

## Two questions with different answers

A pair earns +1 when the larger absolute delay has the higher score at both placements, −1 when it has the lower score at both, and zero for a tie or placement disagreement. A averages these votes within each sign and then equally across signs, paths and draws. F uses the same calculation only for pairs within the same third of the magnitude range 0–5 ms. F tests for order remaining after conditioning on the three intervals. Each sign had 12 to 81 eligible F pairs per path across this archive. Neither effect is an accuracy. The direction of the projection is arbitrary.

| Score | A | A p | F | F p | Draws Q ≥0.64 | X |
|---|---:|---:|---:|---:|---:|---:|
| H · WhAM with matching | −0.629 | 0.00024 | −0.300 | 0.00024 | 6/24 | 0.564 |
| B · WhAM without matching | −0.033 | 0.0779 | −0.006 | 0.7983 | 0/24 | 0.186 |
| D · Codec | +0.380 | 0.00024 | +0.142 | 0.00024 | 0/24 | 0.167 |
| U · Signed acoustic projection | +0.002 | 0.9092 | +0.008 | 0.7598 | 0/24 | 0.000 |
| T · Preceding interval | +0.038 | 0.0610 | +0.008 | 0.7441 | 0/24 | 0.252 |
| K · Three levels from truth | +0.666 | 0.00024 | 0.000 | 1 | 23/24 | 0.729 |
| M · True magnitude | 1 | 0.00024 | 1 | 0.00024 | 24/24 | 1 |
| L · True signed delay | 0 | 1 | 0 | 1 | 0/24 | 0 |

Only H had prespecified inferential tests. We permuted magnitudes within sign for A and within sign and interval for F, preserving both placements together. In 4,095 assignments per test, none matched or exceeded either absolute H effect. The plus-one probabilities were 1/4096, below 0.0125 each. The timing control triggered neither flag. Omitting one draw at a time gave A from −0.633 to −0.625 and F from −0.308 to −0.296. These are sensitivity ranges. Individual draw F values ranged from −0.402 to −0.129. The codec also responded within intervals. The test supplies no comparison of WhAM superiority over the codec or over a purpose-built acoustic magnitude estimator. U was optimized for reproducibility and tracks signed delay in S112.

### Why broad magnitude order failed

For gaps in absolute delay above 1 ms, H consistently decreased in 11,450 of 13,376 pairs (85.6%), increased in 223 and switched order across placements in 1,703. The pooled decreasing proportions were 86.8%, 83.5%, 87.0% and 85.2% for ++, +−, −+ and −− respectively, with the larger magnitude listed first.

Pooling conceals path differences. The registered score takes the lowest increasing fraction C and the lowest decreasing fraction R across the four sign combinations separately for each recording. Every broad stratum had at least 11 pairs. Q combines the two recordings of one draw using C₁C₂ + R₁R₂. X averages this lower bound over 1,104 recording pairs from different draws. We required Q ≥0.64 in at least 18 draws, X ≥0.64 and a passing A test. H had median Q 0.589 and X 0.564. The minimum makes this deliberately demanding. X is not the pooled fraction of correctly ordered events.

For gaps up to 250 µs, H gave 421 increases, 561 decreases and **963 placement disagreements in 1,945 pairs**. This descriptive subset mixes same-sign and opposite-sign pairs. F covers a wider range within the fixed intervals, up to about 1.67 ms, and only same-sign pairs. The F finding cannot establish 250 µs resolution.

## What the three-level control shows

K passed the broad rule with 23 successful draws despite discarding every distinction within a bin. Of 1,945 near pairs, it tied 1,840. It had F = 0 exactly. In contrast, H scores were sensitive to how the magnitudes were assigned within an interval. A representation depending only on those particular three intervals and signs, with exchangeable residual variation, would lack this association. Other boundaries, more levels, a smooth response or indirect acoustic effects remain possible. The exercise does not show a discrete inventory or establish continuity.

## Verification and stop

The [independent audit](s113_verify.py) regenerated synthetic paths, used sorted events, computed transfer bounds as rational numbers and reassigned the actual magnitudes within each group. It agreed on 3,072 stratum rows, 384 path rows, 192 draw rows, all 16 permutation counts and every decision. The largest numerical discrepancy was below 6 × 10⁻¹⁵. No field recordings or independent evaluation were used.

[Summary](s113-summary.csv) · [Decisions](s113-gates.json) · [Hashes](s113-ledger.json) · [Scorer](s113_score.py) · [Examples](s113_examples.py). Detailed tables and fixed synthetic scores are included in the local replay package.
