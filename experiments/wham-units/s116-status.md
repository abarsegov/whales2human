# Peleng · S116 · The magnitude association survives the proxy audit. Two unknown cuts remain possible.

31 December 2026 UTC · [Plan](https://github.com/abarsegov/whales2human/blob/21235125973419151958daa934d0c18db61a9993/experiments/wham-units/s116-plan.md) · [Frozen code](https://github.com/abarsegov/whales2human/commit/67ff77d334e56de7df0366827dac6dd4705596e7) · [Russian guide](s116-readme-ru.md)

**The association is present with the true synthetic magnitude. The evidence is insufficient to reject a three-level explanation with two common unknown boundaries.** Replacing the acoustic proxy with physical magnitude changed the signed within-group score from −0.347 to −0.433, preserving its direction in all 12 evaluation draws. The test of two unknown cuts needed evidence in each of three intervals. It did not find convincing order in the lowest interval.

## What the acoustic measurement changed

We kept the [S115](s115-status.md) projections, anchors, assignments and pairs fixed. Draws 0–11 set the anchors. The following calculation uses draws 12–23, each with two independent synthetic recordings of 30 events. Each recording has two placements of the same waveform. A measures order agreement over all pairs. W selects pairs in the same candidate group at the other placement, so the selected pairs differ by score. Products of comparison signs are averaged within each path and placement, then equally across them. Larger and smaller associations can result from how groups were formed. No delay values entered grouping.

We substituted three coordinates in the same comparison. U measures distance of the four-band acoustic rank from 15.5. R uses the rank of true signed delay in place of the acoustic rank. M compares the physical magnitudes directly. The sign of a projection is arbitrary.

| Projection and comparison | U | R | M | U→R change | R→M change | Direct bound U→M |
|---|---:|---:|---:|---:|---:|---:|
| Matched WhAM H, all pairs A | −0.5749 | −0.5756 | −0.6362 | −0.0007 | −0.0606 | 0.1960 |
| Matched WhAM H, within groups W | −0.3474 | −0.3485 | −0.4334 | −0.0011 | −0.0849 | 0.2886 |
| Unmatched WhAM B, W | −0.0319 | −0.0334 | −0.0385 | −0.0015 | −0.0051 | 0.1965 |
| Codec D, W | +0.3002 | +0.2975 | +0.3127 | −0.0028 | +0.0152 | 0.2305 |
| Preceding interval T, W | −0.0115 | −0.0111 | −0.0133 | −0.0003 | −0.0019 | 0.2008 |

In H W, switching from U to R reversed only 31 of 6,755 comparisons and changed tie status in 96. Going from R to M reversed 757 and changed tie status in 366. The latter substitution includes both using the sample center and losing metric distances. Neither substitution identifies the full noise process of a sensor. The codec also retained a magnitude association.

### A deterministic sign check

For each pair let s be the sign of the score difference and u,m the signs assigned by U and M. Since |s| ≤ 1, the magnitude of the change in the weighted average is at most the weighted mean of |u − m|. A reversal costs two, a one-sided tie one. This uses exactly the weights of W. It needs no independent error assumption.

In H W, there were 788 direct reversals and 366 tie changes. The weighted bound was 0.2886, smaller than the observed magnitude 0.3474. Even before recomputing W with M, these disagreements restricted the result to [−0.6360, −0.0588] after rounding. The observed value −0.4334 lies inside. This certificate concerns this particular synthetic sample. It uses truth to audit disagreement and cannot be carried over to recordings with unknown delays.

## Why perfect signed ranks still lose magnitude information

For n independent continuous observations symmetric around zero, sort by signed value. Compare positions i < j, starting from one. Reveal observations in descending order of magnitude. A negative sign removes the leftmost remaining signed rank and a positive sign the rightmost. The signs are independent fair draws. Write r = n + 1 − j. Rank j has the larger magnitude if the r-th positive sign arrives before the i-th negative sign. Equivalently, there are at least r positives in i + r − 1 fair trials.

This probability exceeds one half exactly when i + j > n + 1. Thus distance of the rank from the middle gives the optimal pair decision using ranks alone under these assumptions. Equal distances give no preference. The same probability is the upper tail at one half of a Beta(i,r) variable by uniform order-statistic spacings.

| Events | Expected signed agreement | Accuracy counting ties as half |
|---:|---:|---:|
| 6 | 0.542 | 77.1% |
| 12 | 0.686 | 84.3% |
| 30 | 0.804 | 90.2% |
| 60 | 0.862 | 93.1% |
| 120 | 0.903 | 95.1% |

The average all-pair loss for n = 30 was 0.1916 in this archive, compared with the expected 0.1959. This is one minus signed agreement, so a reversal has twice the cost of a tie. The expectation does not apply to W, which selects pairs using a related score.

## How we tested unknown cuts

[S113](s113-status.md) found order within fixed thirds after pooling those intervals. That result could arise when a true step lies inside just one or two thirds. Here we allow any two common cuts. At least one open third must then contain no cut. Under the sharp null, reassigning magnitudes within that third, sign and recording leaves projections and eligibility unchanged. This argument requires the same cuts across signs and recordings. It does not require fitting them.

We used all same-sign pairs within each third, without the W selection. For the event with larger magnitude, a higher score at both placements earns +1 and a lower score at both earns −1. Other outcomes earn zero. We averaged within recordings and then equally across all 24. Each conditional test used 8,191 random assignments and the absolute effect. Under the null one of these tests must be valid on a cut-free third. Requiring all three to reject controls the error of the intersection decision without independence between tests. The inputs had already been used in development, so this is an exploratory diagnostic.

| Magnitude range | Pairs | H effect | H p | Codec effect | Timing effect |
|---|---:|---:|---:|---:|---:|
| Lower third, 0–1.67 ms | 518 | −0.045 | 0.38977 | −0.062 | +0.113 |
| Middle third, 1.67–3.33 ms | 580 | −0.407 | 0.00012 | +0.197 | +0.042 |
| Upper third, 3.33–5 ms | 654 | −0.434 | 0.00012 | +0.190 | +0.029 |

The maximum p was 0.38977, above the required 0.0125. The lower third could reflect weak sensitivity, variability or a flat section. The result does not establish a threshold at 1.67 ms. The three-level control with cuts at 1.25 and 3.75 ms produced a middle effect of exactly zero. Both exact magnitude and a **four-level** response passed all three tests. Even rejection would leave more levels and smooth responses possible.

## Audit and scope

The [independent verifier](s116_verify.py) regenerated the input paths, recomputed ranks and masks, checked Beta tails and reassigned actual magnitudes within sign and band. It agreed on 96 draw comparisons, 504 path-band rows, 21 randomization counts and every decision to within 2 × 10⁻¹⁵. The [examples](s116_examples.py) enumerate all sign configurations through n = 9. Prior discovery failures and W2 and C134 remain. The projection used extra synthetic grouping at training, the development archive is known and there was no new inference, field data or independent assessment.

[Substitution table](s116-summary.csv) · [Band tests](s116-bands.csv) · [Rank benchmark](s116-benchmark.csv) · [Decisions](s116-gates.json) · [Hashes](s116-ledger.json)
