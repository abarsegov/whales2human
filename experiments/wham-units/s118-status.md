# Peleng · S118 · Magnitude order transfers, alternation remains unresolved

31 December 2026 UTC · [Registered plan](https://github.com/abarsegov/whales2human/blob/4d26b73b478273d992c641d7701c370a21cdc458/experiments/wham-units/s118-plan.md) · [Frozen code](https://github.com/abarsegov/whales2human/commit/a8599389a9e5889fca0de6a4a6d9e2db7f4002d5) · [Russian guide](s118-readme-ru.md)

**The fixed WhAM projection tracks differences in absolute delay within all tested common partitions. Its temporal statistic failed to detect the planted alternation against independent delays.** One contrast against a smooth process passed. Absolute delay alone reproduced the direction of that contrast in every draw. Inferring a switch mechanism or discrete units from this result would be unwarranted.

## Magnitude test

The [S117 test](s117-plan.md) asks whether at most two shared cuts of absolute delay can account for the response under a sharp conditional invariance assumption. The test uses known simulated magnitudes, paths and signs. Every possible assignment to one, two or three contiguous intervals is tested at both placements. The table gives the largest exact two-sided p over the full search. All H results were negative across all 258,841 assignments and both placements. Each maximum was below the prespecified limit of 0.0125.

| Panel | Sign changes / 696 | H maximum p | Codec maximum p |
|---|---:|---:|---:|
| I12, fixed S117 reference | 345 | 3.22 × 10⁻⁶ | 0.760 |
| G12, frequent switching | 626 | 8.59 × 10⁻⁵ | 1 |
| I00, other nuisance draws | 337 | 2.41 × 10⁻⁸ | 0.162 |
| G00, both changes | 638 | 1.07 × 10⁻⁶ | 1 |

The exact magnitude control passed throughout. The three-level control, preceding interval, unmatched WhAM and codec each had at least one compatible partition in every panel. The four-level fixture passed on the three new panels and missed the earlier reference. This test cannot count levels or establish continuity. It targets shared cuts with within-cell exchangeability conditional on path, sign and eligibility. An unmodeled response with variable thresholds remains possible. See [panel totals](s118-transfer.csv) and [decisions](s118-gates.json).

## Temporal test

The [anonymous lock](s118-lock.json) recorded one centered lag statistic on midranks per eligible score series. Lower values indicate stronger alternation. The test used 24 paired draws, two paths averaged within draw and two window placements 30 ms apart. A draw votes only if both differences have the same strict sign. Other draws stay in the denominator. Each of the five H comparisons required p ≤ 0.01 and median shifts of at least 0.10 in the winning direction at both placements.

G has 90% sign-switch probability. I has independent signed delays. C is a transformed Gaussian autoregression. S has a smooth transition density and independent uniform magnitudes. G and S both have uniform independent magnitudes before conditioning on signs. Their signed temporal structure differs.

| H contrast | Negative / positive / other | Median at 0 ms | Median at 30 ms | p |
|---|---:|---:|---:|---:|
| G − I | 13 / 1 / 10 | −0.101 | −0.129 | 0.839 |
| C − I | 0 / 14 / 10 | 0.188 | 0.203 | 0.541 |
| S − I | 10 / 7 / 7 | 0.036 | −0.057 | 1 |
| G − C | 23 / 0 / 1 | −0.324 | −0.331 | 2.98 × 10⁻⁶ |
| G − S | 12 / 1 / 11 | −0.111 | −0.090 | 1 |

**Stop the mechanism claim.** G − I and G − S failed. Large median shifts alone were insufficient when placements disagreed. Only G − C passed. The same direction appeared for true absolute delay in 24/24 draws. Correlated magnitudes in C provide a plausible alternative explanation.

The four-band acoustic control and the signed-delay fixture both detected G, C and S against I in 24/24 draws per comparison. Neither separated G from C or S by this statistic. Even perfect access to signed delays leaves ambiguity here. The preceding interval, unmatched WhAM and codec had no qualifying contrast.

The magnitude fixture also showed a G − I difference in 21/24 draws (p = 0.000277), despite identical population laws for absolute delay. The independent verifier regenerated this observed imbalance from the original random streams. These particular paths make a poor basis for attributing a temporal difference to the sign law. This was a descriptive control with no family correction across controls. A future synthetic test could reuse exactly the same magnitude sequence when changing the signs, with a sign-insensitive placebo and fresh draws. Such a test would target sensitivity to signs. Discreteness would still require a separate smooth alternative.

## Scope and verification

The input was [S112](s112-status.md) on known S99 simulations. H used a matched grouping of training variants on S102. All 384 signal series had 30 automatic detections, and 96 noise-only series were ineligible. Noise abstention belongs to the existing eligibility rule. The lag test never classified an eligible noise series. Both placements share waveform content. No new model fits, recording access, independent data or field conclusions. Earlier stops, W2 and C134 remain in force.

The [independent verifier](s118_verify.py) reconstructed delays, checked timing and masks, formed ranks by pairwise comparisons, and used ordered lists and Pascal sums for all 21,742,644 vote counts and 126 extrema. It checked 35 paired contrasts and all decisions. The largest numeric discrepancy in table comparisons was 1.12 × 10⁻¹⁶ or less. The [ledger](s118-ledger.json) pins outputs. [Means](s118-means.csv) and [contrasts](s118-contrasts.csv) are available here. Full votes, draw values, scan extrema, projection data and image are in the local reproduction bundle. The fixed-study thresholds are diagnostic on an archive that has already informed method development.
