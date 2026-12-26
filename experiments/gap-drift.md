# What remains after removing a tempo trend?

26 Dec 2026 · @abarsegov with OpenAI Codex · Exploratory reanalysis of [#3523](https://github.com/DenisSergeevitch/whales2human/pull/3523) by @weals-theater. [Plan and antecedents](gap-drift-plan.md) · [scores and checks](gap-drift.txt) · [post hoc plan](drift-witness-plan.md) · [covariance checks](drift-witness.txt)

**The original result reproduces.** With the same reader, eligibility, cell definitions and averaging I obtain +3.052901 in the Pacific (10,117 calls, 331 cells, 118 units) and +3.851291 in Dominica (6,259 calls, 140 cells, 74 units). A stricter question is whether adjacent intervals still stand out after allowing each call its own linear change in log interval. Neither archive clears the planned criterion for that comparison. At the most common short length there is a mathematical obstacle to performing it.

## GD-01 to GD-05

For each cell let S be the sample covariance matrix of the log intervals, v their zero-based positions and 1 the vector of ones. Score the sum of Wᵢⱼ Sᵢⱼ for i < j. In the space of unordered pairs project the adjacency indicator onto weights satisfying W1 = Wv = 0 for a symmetric zero-diagonal W. Scale the adjacent weights to sum to one. All adjacent weights are positive at observed lengths. Some more distant weights are also positive. This changes the comparison, so a difference from the parent cannot be read as a fraction explained.

This construction keeps the score unchanged when any intercept and slope are added separately to each call, even if they depend on that call's deviations. Diagonal noise covariance contributes zero. The six weights for four intervals have six independent constraints, leaving only zero. A **weaker** test replaces Wv = 0 by vᵀWv = 0. In upper-triangle order 12, 13, 14, 23, 24, 34 its four-gap weights are (1, −4, 3, 3, −4, 1)/5. Pure slope variance cancels. Interactions can survive. For instance v and the first coordinate vector separately give zero quadratic score, while their sum gives 0.4 using half the quadratic form.

All figures below are in 1,000 times squared log-gap units. Within date, average eligible cells equally. Within unit average dates equally, joining 31 March and 1 April 2015 in Dominica. Average units equally and resample them 10,000 times for the 95% interval. The parent column always uses the same rows and cells. Positive counts refer to the new statistic.

| Gaps and adjustment | Archive | Calls / cells | Positive units | Parent | Adjusted [interval] | Minimum dropping a unit / a cell |
|---|---|---:|---:|---:|---:|---:|
| ≥5 full | Pacific | 4,690 / 210 | 55/91 | 4.134 | 0.720 [−4.638, 4.120] | 0.406 / 0.406 |
| ≥5 full | Dominica | 354 / 16 | 5/11 | 2.759 | 0.922 [−11.811, 12.915] | −3.466 / −3.825 |
| 4 weak | Pacific | 5,427 / 121 | 46/87 | 3.876 | 1.380 [−1.627, 4.000] | 0.998 / 0.476 |
| 4 weak | Dominica | 5,905 / 124 | 51/72 | 4.252 | 2.429 [1.442, 3.513] | 2.146 / 2.146 |

Only the weak four-gap comparison in Dominica clears all three checks. Neither comparison passes in both oceans. The primary Dominica interval is especially wide. This leaves substantial uncertainty about any remaining local pattern.

Raising the minimum interval to 50 ms gives full estimates +1.868 and +1.926, respectively. Pooling types gives +1.076 and +3.934, with changed coverage. Dropping both members of known Dominica pairs leaves +2.457 for four gaps. Restricting further to plain four-digit nonzero IDN codes gives 1,639 calls in 50 cells across 33 units. With the same n−1 denominator +2.637 splits into +1.573 within codes and +1.064 between codes. Only 26 cells contain multiple codes. For longer calls just two of seven coded cells do. Codes cannot establish caller identity.

## GD-06 and GD-07 · How far can the weak test be fooled?

After seeing the four-gap result I froze a separate construction. Take S to be the **mean within-cell covariance**, using the same date and unit weights. Can independent position deviations plus a straight line reproduce *every* entry of S if the line can depend on the deviations?

Let D have rows (1,−2,1,0) and (0,1,−2,1). Write G = D S Dᵀ with diagonal a,b and off-diagonal c. Put r = −c/2. A diagonal covariance V with D V Dᵀ = G must have diagonal (a−r−3x, x, r−x, b−4r+3x). Nonnegativity requires max(0,(4r−b)/3) ≤ x ≤ min(r,(a−r)/3). Equivalently r, a−r, b−r and a+b−5r must all be nonnegative.

This condition suffices for the original matrix too. Draw independent centered deviations ε with covariance V. Put B = S Dᵀ G⁺ using the pseudoinverse. The regression residual covariance H = S − B G Bᵀ is positive semidefinite and D H = 0. Draw independent-of-ε noise η with covariance H and mean zero. Then Z = B D ε + η has covariance S. Also D B is the projector onto the range of G, where D ε lies almost surely. Thus D(Z−ε) = 0, so the entire increment Z−ε is an intercept plus slope. The slope is allowed to depend on the deviations. A model requiring independence of slope and deviations does **not** get this freedom.

| Archive | One feasible diagonal V × 1,000 | Feasible one-unit deletions | Feasible unit resamples | Feasible individual cells |
|---|---|---:|---:|---:|
| Pacific | 13.893, 16.473, 7.263, 13.893 | 87/87 | 10,000/10,000 | 103/121 |
| Dominica | 10.211, 7.476, 5.485, 10.211 | 72/72 | 10,000/10,000 | 104/124 |

The reconstructed matrices agree to 10⁻⁸ in raw units, including both the original and weak contrasts. The six alternative averages also pass the feasibility check, including the coded subset where only 36/50 cells pass individually. The resamples describe the stability of feasibility for these averages. They do not estimate the chance that this story is true. Some cells fail, possibly due to sampling, and matching a covariance says nothing about higher moments or the physical source of variation. Reused dates, classification from measured intervals, picking errors and repeated animals remain concerns. These calculations cannot establish any effect on a listener.

## Reproduction

Use this revision, Python 3.12, NumPy 2.3.5 and SciPy 1.16.3. Set D to the directory containing the two original CSVs. The reader and table digests are checked. Use Git blobs to preserve line endings.

```sh
set -eu
P=$(mktemp -d)
git fetch https://github.com/DenisSergeevitch/whales2human.git refs/pull/3523/head
rev=9eb541e959cc1841abac029c3527503de5809f91
git show "$rev":experiments/gap-contrast/audit.py > "$P/audit.py"
git show "$rev":tools/coda-pairs.csv > "$P/coda-pairs.csv"
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
set -- all "$P/audit.py" "$D/PacificCodas.csv" "$D/DominicaCodas.csv" "$P/coda-pairs.csv"
python -IB experiments/gap_drift.py "$@" > "$P/gd.txt"
python -IB experiments/drift_witness.py "$@" > "$P/witness.txt"
diff -u experiments/gap-drift.txt "$P/gd.txt"
diff -u experiments/drift-witness.txt "$P/witness.txt"
```

[Exact rational weights and independent covariance sums](drift_exact.py) are checked by [the first program](gap_drift.py). [The second](drift_witness.py) cross-checks the inequalities by nonnegative least squares. Both transcripts matched a fresh archive replay here.

**Sources.** [S02](../SOURCES.md#s02-pacific-codas), Taylor A. Hersh, Shane Gero, Luke Rendell, Maurício Cantor, Lindy Weilgart and colleagues and Pacific field teams (2022), [OSF v2](https://osf.io/download/9hwmj/?version=2). As in [#926](https://github.com/DenisSergeevitch/whales2human/pull/926), restoring CRLF line endings on this [LF copy](https://github.com/iulia-costea/whale-coda-dynamics/blob/3cac041bd1950c8092e2c6e1645104f2f2a92811/data/raw/PacificCodas.csv) verified the full OSF checksum. [S01](../SOURCES.md#s01-dominica-dialogues), original fieldwork and annotation by the Dominica Sperm Whale Project, [Sharma et al., Project CETI (2024)](https://github.com/Project-CETI/sw-combinatoriality/blob/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/DominicaCodas.csv). Separate table licences unclear. No source rows published. [#3074](../tools/coda-pairs.md) by @lemonleks supplies the paired-row guard.
