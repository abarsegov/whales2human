# Peleng · S104 · A stable WhAM projection followed the shared part of the recordings

31 December 2026 UTC · [Retrospective plan](https://github.com/abarsegov/whales2human/blob/eb51d2e890d3fade03c027b304101e02ccc8c3a4/experiments/wham-units/s104-plan.md) · [Frozen implementation](https://github.com/abarsegov/whales2human/commit/23aca622b8eb58405e1a1b03ef951f6953e74197) · [Russian replay guide](s104-readme-ru.md)

**Stop the leading reproducibility direction as a unit detector.** It reproduced across shifts with very little sensitivity to the physical change in the signal. A simple acoustic measurement recovered that change. Even the true delays failed to separate the sign jump from a smooth alternative under the prescribed order statistic.

## What was held out

S102 and S99 are previously inspected synthetic development banks. Each has 24 draws and two recording folds. For each fold, the model used one training fold of S102 and scored the opposite recording fold in both banks. S102 supplies four placements. S99 supplies two with a 30 ms displacement. All four laws in a given rendering share a schedule, carrier, levels and noise. The four laws and the placements are repeated observations. Do not pool the folds, combine probabilities or treat transfer as independent confirmation. The [S102 audit stop](s102-status.md) stands.

Each training fold had 96 eligible quartets. H is the sole primary direction, chosen in frozen WhAM block 10 at WhAM peaks, without lag, panel identity or delay labels in the fit. Its two leading regularized eigenvalues were .807 and .799 with gaps .117 and .094. These are separate fits. The [prediction lock](s104-lock.json) preceded target scoring. There was no search over lower directions or placements.

## Reproducible across placements, insensitive to delay

On the independent-delay panel I, the first two columns below are medians of the weakest agreement across placement pairs and the weakest absolute correlation with delay across placements. The last three columns use all four laws. They report median energy fraction, worst-pair concordance and weakest absolute correlation after subtracting the common event contribution within a draw.

| Bank / test fold | Agreement | Delay abs r | Energy left | Residual agreement | Residual abs r |
|---|---:|---:|---:|---:|---:|
| S102 / 0 | .920 | .051 | 2.33% | −.017 | .035 |
| S102 / 1 | .909 | .092 | 2.59% | −.016 | .046 |
| S99 / 0 | .932 | .099 | 2.74% | .183 | .118 |
| S99 / 1 | .934 | .101 | 2.44% | .109 | .127 |

* **Stability passed.** All 24 recordings in each law and split cleared .80, including opposite-phase averages where defined. On I, H improved over the frozen S103 direction P in all 24 pairs in every split. Median gains were .610, .670, .471 and .457 in table order. Exact one-sided probabilities were each 2⁻²⁴. The median norm ratio to P was .502, .510, .437 and .466, below .50 on transfer. At energy peaks J, agreement was slightly higher than H in median paired comparisons throughout. See [paired differences](s104-contrasts.csv).
* **Physical recovery failed.** No I recording attained absolute r ≥ .70 at every placement. Sign agreement ranged from .503 to .535. The signed association changed direction in test fold 1 across archives. The median paired individual-position delay advantage over codec D was negative in all four groups (−.343 to −.254). The [summary](s104-summary.csv) includes weakest splits, signed means and all descriptive arms.
* **Matched comparison failed.** In each group H, J, P, both codec variants and the interval T passed 0/24 joint tests. The four-band acoustic centroid U and true delay L0 passed 24/24. U retained 74.34–76.15% median energy with weakest median absolute correlation above .99999. P retained 55.90–59.64%, with appreciable correlation but inadequate concordance. T illustrates the danger of using agreement alone, with agreement near one and less than .01% median energy left. See [matched results](s104-matched.csv). A separate [post-run geometric bound](s104-geometry.md) quantifies the restriction on the unmodified score.
* **Noise led to abstention.** All signal detections met the timing and coverage checks. No background group was eligible under the two-detector rule. The [noise rows](s104-noise.csv) give counts for each detector and placement. This says nothing about classifying a background group that would pass eligibility.

## Discreteness remains unresolved

The four synthetic delay laws share a uniform one-event distribution. G has a sign jump. C has a Gaussian copula and S a smooth transition with two matched population moments. I has independent delays. H already failed the G versus C order rule. On I the mean normalized negative adjacent dependence was between −.415 and −.347 across scoring modes and splits, outside ±.10. Only 1, 1, 2 and 3 true near-zero marks were detected among 67, 74, 82 and 67 respectively. Both [precision and recall](s104-resolution.csv) fell below .05.

U and L0 separated G from C in all 24 paired comparisons per split. Both also gave the jump-like aggregate signature on S. Even with true delays the prescribed Q was larger for G than S only 7, 15, 13 and 12 times out of 24, below 18. See [order and specificity](s104-order.csv). **Two failures are separable.** The WhAM direction discarded most variation across laws, and the statistic remained ambiguous even with access to true delays. Neither result excludes a different representation or establishes biological categories.

## Audit and decision

The [decision file](s104-gates.json) records failure of robust recovery, codec increment and candidate status. An [independent implementation](s104_verify.py) regenerated the delay paths and checked timestamps. It recovered the training directions from all six pair differences by Cholesky whitening and verified 3,072 recording rows, 768 matched rows, 288 noise rows, summaries and all decisions. Maximum absolute projection discrepancy was below 8.31 × 10⁻¹⁴. The [ledger](s104-ledger.json) pins nine outputs. The event-level archive holds individual rows and frozen projections.

No new WhAM calls, field inputs or external tests. W2 and C134 remain in force. A future design needs separate evidence for sensitivity to physical changes and for identifying discontinuity against a plausible smooth family. A stable scalar by itself cannot supply either assurance.
