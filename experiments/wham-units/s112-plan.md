# Peleng · S112 · Can a delay ordering transfer without training on delay values?

31 December 2026 UTC · [S111 supervised contrast](https://github.com/abarsegov/whales2human/blob/5b1c97a812a08e1c41c3395027530041f93776c7/experiments/wham-units/s111-status.md) · [S104 common response](s104-status.md) · [S108 geometry](s108-status.md)

## Question and limits

S111 obtained good broad ordering from a supervised scalar probe. S104 found a reproducible but mostly shared response. Remove shared variation **during training only** by grouping four matched synthetic variants of the same path. Ask whether a single axis transfers to one recording at a time, with no supplied delays, direction of the scale, event times or grouping of variants at prediction. Matching synthetic versions is extra supervision about common nuisance. This diagnostic is not unsupervised discovery from an arbitrary recording. A continuous answer and failure to transfer are allowed.

Use the already inspected development archives S102 for fitting and S99 for scoring. Freeze the plan and core implementation before fitting. Lock all projection scores before opening either delay file for scoring. File hashing is allowed. No S107 or S111 supervised predictions, coefficients or delay information in the fit. Use the S107 sums and differences of the two frame averages. Keep automatic peaks and S107 eligibility. There are 24 draws with two renderings per bank, four signal versions with matched timing, phase, level and background within a rendering, and matched noise. S102 has four placements. S99 has two at 0 and 30 ms. Previous stops including S102, W2 and C134 stand. No new model inference, field access, external tests or schedule changes.

## A single fitted direction

Recover anonymous group membership from deterministic input identifiers and detector coverage. Within each S102 rendering retain all four eligible version sets at the same 30 ordinal slots. No version identity or delay value may enter the estimator. Keep every eligible set, require exactly four per rendering and check their origins after lock. For each placement of each recording center every feature across the 30 detected events. Divide each feature block by a single positive scale, the square root of its mean squared row norm across all centered training observations, before any matching. Reuse the training scales. No per-event normalization.

| Arm | Source | Training |
|---|---|---|
| H | Frozen WhAM block 10, difference and sum | Matched, primary |
| B | Identical WhAM features | Unmatched control |
| D | Codec, difference and sum at WhAM peaks | Matched |
| U | Native acoustic four-band centroids | Matched positive control |
| T | Preceding interval | Direct scalar, negative control |

For matched training subtract the four-version mean at every rendering, placement and event. For B skip that subtraction. Stack the 5,760 rows at each placement as X_j. Use a common denominator equal to the number of rows in each covariance. With M the mean across four placements, solve

```
T = mean_j(X_jᵀX_j) / 5760
A = (4 MᵀM / 5760 − T) / 3
ridge = trace(T) / dimension
A v = λ (T + ridge I) v
```

Use only the leading direction, unit Euclidean norm, with its largest absolute coordinate positive. Require a positive leading value and relative leading gap greater than 10⁻⁹ times the spectral radius, no runner-up. Report values, gaps and unpenalized training ratios. This is the S104 reproducibility objective with different inputs and matching. B is the direct ablation.

For S99, process each eligible anonymous input on its own. Apply recording centering, training scales and the fixed vector. Divide by the root mean squared scalar score over that recording. Require nonzero norm and retain the arbitrary axis orientation. T uses the same centering and scalar normalization. The archive checks coverage jointly but no other recording supplies a score feature or normalization. No test pairing, time order, condition, complementary placement, true coordinate or label-based sign flip is used to select a direction or rank events. Keep masks and named detector counts for all inputs.

## Orientation-free evaluation

After lock, form two tasks. The primary one takes all 435 event pairs within each independent-delay I recording. Only that recording's two placements enter its ordering. The secondary one uses the six pairs of matched versions at each of 30 slots as in S111. It uses pairing at evaluation and changing context may affect its results. Report broad gaps >1000 µs, near gaps (0,250] µs, and all gaps. These bands are defined by the evaluation coordinate only.

For each rendering let C be the fraction of eligible pairs correctly ordered at both placements under the frozen orientation, and R the fraction reversed at both. A score separation ≤10⁻⁹ in absolute value in either placement is a tie and fails. Record ties, discordant placements, C+R and the number of pairs. Empty sets contribute zero to all success metrics and are reported. Never select the larger of C and R.

For each draw with two renderings a and b use

```
Q = C_a C_b + R_a R_b.
```

This is the fraction of comparisons between one pair from each rendering for which a common orientation works across both pairs and all placements. It is invariant to global reversal. To prevent an independent reversal per draw, also compute X, the average of this product-sum over all unordered pairs of renderings from different draws. Weight renderings equally. Neither pairs, repeated placements nor products are independent trials. Report the mean and median Q, the number of draws at Q ≥0.64, and X. The target 0.64 corresponds to two recordings each correctly ordering 80% in a common direction. It is a demanding joint criterion and does not require each individual rate to exceed 80%.

For I only, evaluate a sharp sign-reversal null. The independent uniform path distribution permits reversal of the signs of all its delays, holding magnitudes and relative signs fixed. Under the sharp null the reversal changes neither eligibility nor scores. Independently reverse each entire path, including both placements together. This swaps C and R and keeps coverage and stability fixed. Use 8,191 random assignments via PCG64 seed 261231112, row-major uniforms of shape (8191,48) below .5 mean swap. Reuse assignments across arms and bands. Compare X by upper tail with tolerance 10⁻¹² and add one to both counts. This is not a test of discontinuity or a universal chance baseline. Label reassignment does not rerender audio.

## Gates, verification and stop

For primary I broad require ≥18 of 24 Q successes, X ≥0.64 and sign-reversal p ≤0.0125. U must pass and T fail. Require H to pass these conditions before a transfer claim. For matched training advantage over B and model advantage over D, separately require the main pass plus median paired Q gain ≥0.05 with ≥18 strict wins (>10⁻¹⁰). Report other tasks, arms and bands descriptively only. No refit, direction selection or alternative sign rule after inspecting results.

Check pins, unique input hashes, archived detector timestamps against the original timing criteria, coverage of every signal, no eligible noise, and numerical integrity. Verify analytic fixtures for matching, global and local reversal, ordering ties and centering. Independently recalculate the training axes from source arrays with a different covariance and eigensolver implementation. Require agreement of normalized transfer scores and eigenvalues within 10⁻⁷, identical order decisions and draw counts, and separate scoring from sorted pair lists with direct sign tests to the same tolerance. Stop on any discrepancy, degeneracy or budget failure. One projection lock, one score and independent audits, then replay the compact projection archive. Supply scripts and input hashes for reproduction from the retained S107 feature archive. Budget 90 CPU minutes and 512 MiB additional retained disk. No duplicated large feature archives.
